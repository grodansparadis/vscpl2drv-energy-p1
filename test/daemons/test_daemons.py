#!/usr/bin/env python3
"""The driver under both VSCP daemons

    python3 test/daemons/test_daemons.py --driver build/libvscpl2drv-energy-p1.so \\
        --vscpd ../vscp-tcpip-daemon/build/bin/vscpd \\
        --mqttvscpd ../vscp-mqtt-daemon/build/mqttvscpd

Feeds captured P1 telegrams (python/hanp1_1.data) to the driver over a
virtual serial port (socat) and checks that the measurement events reach a
client of each daemon:

  vscp-tcpip-daemon  a text protocol client (RCVLOOP)
  vscp-mqtt-daemon   mosquitto_sub on a private mosquitto broker

and that the daemon keeps running and logging, and stops cleanly. A daemon
that is not given is skipped. Needs socat, PyNaCl (for the tcpip daemon
password hash) and mosquitto with mosquitto_sub (for the mqtt daemon).
"""

import argparse
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TELEGRAMS = os.path.join(ROOT, "python", "hanp1_1.data")
DRIVER_CONFIG = os.path.join(ROOT, "resources", "linux", "energyp1.json")

ARGS = None
DRIVER_GUID = "FF:FF:FF:FF:FF:FF:FF:F5:E1:00:00:00:00:00:00:00"
IDLE_DRIVER_GUID = "FF:FF:FF:FF:FF:FF:FF:F5:E2:00:00:00:00:00:00:00"
CLASS_MEASUREMENT_STR = 1040  # CLASS2.MEASUREMENT_STR, used by the default configuration
ENERGY_OUT = "40649.246"      # 1-0:1.8.0 (type 13, sensor index 0) in the first telegram


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_port(port, process, log_path, timeout=15):
    deadline = time.monotonic() + timeout
    while True:
        if process.poll() is not None:
            raise RuntimeError("exited early, see " + log_path)
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            return
        except OSError:
            if time.monotonic() > deadline:
                raise RuntimeError("did not start, see " + log_path)
            time.sleep(0.1)


def stop(process, timeout=20):
    """SIGTERM, then the exit code (None if it had to be killed)"""
    if process.poll() is not None:
        return process.returncode
    process.send_signal(signal.SIGTERM)
    try:
        return process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        return None


class Rig:
    """Temporary folder, virtual serial port and driver configuration"""

    def __init__(self):
        self.folder = tempfile.mkdtemp(prefix="energy-p1-daemon-test-")
        self.processes = []
        self.logs = []
        self.port_driver = os.path.join(self.folder, "tty-driver")
        self.port_meter = os.path.join(self.folder, "tty-meter")
        self.spawn(["socat", "PTY,raw,echo=0,link=" + self.port_driver, "PTY,raw,echo=0,link=" + self.port_meter],
                   "socat.log")
        deadline = time.monotonic() + 5
        while not (os.path.exists(self.port_driver) and os.path.exists(self.port_meter)):
            if time.monotonic() > deadline:
                raise RuntimeError("socat did not create the serial ports")
            time.sleep(0.05)

        with open(DRIVER_CONFIG) as handle:
            config = json.load(handle)
        config["serial"]["port"] = self.port_driver
        config["serial"]["dtr-on-start"] = False
        config["logging"]["console-enable"] = False
        config["logging"]["file-log-path"] = os.path.join(self.folder, "driver.log")
        config["logging"]["file-log-level"] = "debug"
        config["logging"]["file-log-max-size"] = 10 * 1024 * 1024
        self.driver_config = os.path.join(self.folder, "energyp1.json")
        with open(self.driver_config, "w") as handle:
            json.dump(config, handle, indent=2)

        # A second driver object in the same daemon, on a port without a meter
        config["serial"]["port"] = os.path.join(self.folder, "no-such-port")
        config["logging"]["file-log-path"] = os.path.join(self.folder, "driver-idle.log")
        self.idle_driver_config = os.path.join(self.folder, "energyp1-idle.json")
        with open(self.idle_driver_config, "w") as handle:
            json.dump(config, handle, indent=2)

        self.feeder = None
        self.feeding = threading.Event()

    def path(self, name):
        return os.path.join(self.folder, name)

    def spawn(self, argv, log_name, **kwargs):
        log = open(self.path(log_name), "w")
        self.logs.append(log)
        process = subprocess.Popen(argv, stdout=log, stderr=subprocess.STDOUT, cwd=self.folder, **kwargs)
        self.processes.append(process)
        return process

    def level2_drivers(self):
        """The driver twice: on the meter port and idle"""
        return [{
            "enable": True,
            "name": "energy-p1",
            "path-driver": os.path.abspath(ARGS.driver),
            "path-config": self.driver_config,
            "guid": DRIVER_GUID,
        }, {
            "enable": True,
            "name": "energy-p1-idle",
            "path-driver": os.path.abspath(ARGS.driver),
            "path-config": self.idle_driver_config,
            "guid": IDLE_DRIVER_GUID,
        }]

    def feed(self):
        """Write the captured telegrams to the meter side, over and over"""
        with open(TELEGRAMS, "rb") as handle:
            # A meter ends lines with CR LF (the CRC covers the CR), the captures only with LF
            data = handle.read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")

        def run():
            fd = os.open(self.port_meter, os.O_WRONLY | os.O_NOCTTY)
            try:
                while not self.feeding.is_set():
                    for start in range(0, len(data), 256):
                        if self.feeding.is_set():
                            break
                        os.write(fd, data[start:start + 256])
                        time.sleep(0.02)
                    time.sleep(0.5)
            except OSError:
                pass
            finally:
                os.close(fd)

        self.feeder = threading.Thread(target=run, daemon=True)
        self.feeder.start()

    def close(self):
        self.feeding.set()
        if self.feeder:
            self.feeder.join(timeout=5)
        for process in reversed(self.processes):
            stop(process, timeout=5)
        for log in self.logs:
            log.close()
        if ARGS.keep:
            print("Kept " + self.folder, file=sys.stderr)
        else:
            shutil.rmtree(self.folder, ignore_errors=True)


class TextClient:
    def __init__(self, port):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=10)
        self.buffer = b""
        self.read_until_ok()

    def read_until_ok(self):
        while b"+OK" not in self.buffer and b"-OK" not in self.buffer:
            data = self.sock.recv(4096)
            if not data:
                break
            self.buffer += data
        reply, self.buffer = self.buffer, b""
        return reply.decode(errors="replace")

    def command(self, text):
        self.sock.sendall(text.encode() + b"\r\n")
        return self.read_until_ok()

    def lines(self, timeout):
        """Lines received until timeout"""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            self.sock.settimeout(max(0.1, deadline - time.monotonic()))
            try:
                data = self.sock.recv(4096)
            except socket.timeout:
                break
            if not data:
                break
            self.buffer += data
            while b"\r\n" in self.buffer:
                line, self.buffer = self.buffer.split(b"\r\n", 1)
                yield line.decode(errors="replace")

    def close(self):
        self.sock.close()


class DriverUnderDaemonsTest(unittest.TestCase):

    def setUp(self):
        self.rig = Rig()

    def tearDown(self):
        self.rig.close()

    def assertDriverLogged(self):
        with open(self.rig.path("driver.log")) as handle:
            text = handle.read()
        self.assertIn("Logging has been set up", text, "the driver log file is empty")

    # ---------------------------------------------------------------------

    def test_vscp_tcpip_daemon(self):
        if not ARGS.vscpd:
            self.skipTest("no --vscpd")
        import nacl.pwhash

        rig = self.rig
        port = free_port()
        password = uuid.uuid4().hex
        with open(rig.path("vscp.key"), "w") as handle:
            handle.write(os.urandom(32).hex().upper() + "\n")
        config = {
            "guid": "FF:FF:FF:FF:FF:FF:FF:F5:00:00:00:00:00:00:00:01",
            "logging": {"file-enable-log": False, "syslog-enable-log": False, "udp-enable-log": False,
                        "console-enable-log": True, "console-log-level": "debug"},
            "security": {"key": rig.path("vscp.key")},
            "tcpip": {"interface-address": "tcp://127.0.0.1:{}".format(port)},
            "remoteuser": [{"username": "admin", "password": nacl.pwhash.str(password.encode()).decode(),
                            "privilege": "admin", "allowed_remotes": "", "allowed_events": "*:*"}],
            "drivers": {"level1": [], "level2": rig.level2_drivers()},
        }
        with open(rig.path("vscpd.json"), "w") as handle:
            json.dump(config, handle)
        daemon = rig.spawn([os.path.abspath(ARGS.vscpd), "-s", "-r", rig.folder, "-c", rig.path("vscpd.json")],
                           "vscpd.log")
        wait_port(port, daemon, rig.path("vscpd.log"))

        client = TextClient(port)
        self.assertIn("+OK", client.command("USER admin"))
        self.assertIn("+OK", client.command("PASS " + password))
        client.sock.sendall(b"RCVLOOP\r\n")
        rig.feed()

        events = []
        for line in client.lines(timeout=15):
            parts = line.split(",")
            if len(parts) > 6 and parts[1] == str(CLASS_MEASUREMENT_STR):
                events.append(parts)
                if len(events) >= 10:
                    break
        client.close()

        self.assertGreaterEqual(len(events), 10, "no measurement events from the driver, see " + rig.folder)
        for parts in events:
            self.assertTrue(parts[6].upper().startswith(DRIVER_GUID[:-6]), parts[6])
        # head,class,type,obid,datetime,timestamp,GUID,index,zone,subzone,unit,value...
        values = ["".join(chr(int(b, 0)) for b in parts[11:] if int(b, 0)) for parts in events
                  if parts[2] == "13" and int(parts[7], 0) == 0]
        self.assertIn(ENERGY_OUT, values[0] if values else "", "no energy out measurement in " + ",".join(events[0]))
        self.assertIsNone(daemon.poll(), "vscpd stopped")
        self.assertDriverLogged()

        rc = stop(daemon)
        self.assertEqual(0, rc, "vscpd did not stop cleanly (rc={}), see {}".format(rc, rig.path("vscpd.log")))

    # ---------------------------------------------------------------------

    def test_vscp_mqtt_daemon(self):
        if not ARGS.mqttvscpd:
            self.skipTest("no --mqttvscpd")
        rig = self.rig
        broker_port = free_port()
        with open(rig.path("mosquitto.conf"), "w") as handle:
            handle.write("listener {} 127.0.0.1\nallow_anonymous true\npersistence false\n".format(broker_port))
        broker = rig.spawn(["mosquitto", "-c", rig.path("mosquitto.conf")], "mosquitto.log")
        wait_port(broker_port, broker, rig.path("mosquitto.log"))

        base_topic = "energy-p1-test-{}".format(uuid.uuid4().hex[:8])
        mqtt = {
            "host": "127.0.0.1", "port": broker_port, "user": "", "password": "", "clientid": "",
            "publish-format": "json", "subscribe-format": "auto", "qos": 0,
            "bcleansession": True, "bretain": False, "keepalive": 60, "bjsonmeasurementblock": True,
            "topic-daemon-base": base_topic + "/daemon/", "topic-drivers": "drivers",
            "topic-discovery": "discovery",
            "subscribe": [],
            "publish": [{"topic": base_topic + "/{{guid}}/{{class}}/{{type}}", "qos": 0, "retain": False,
                         "format": "json"}],
        }
        drivers = rig.level2_drivers()
        for driver in drivers:
            driver["mqtt"] = dict(mqtt)
        config = {
            "runasuser": "",
            "guid": "FF:FF:FF:FF:FF:FF:FF:F5:00:00:00:00:00:00:00:02",
            "servername": "energy-p1 test",
            "classtypedb": rig.path("vscp_events.sqlite3"),
            "maindb": rig.path("vscp.sqlite3"),
            "discoverydb": rig.path("vscp.sqlite3"),
            "vscpkey": "",
            "logging": {"file-enable-log": False, "file-path": rig.path("mqttvscpd-file.log"),
                        "syslog-enable-log": False, "udp-enable-log": False,
                        "console-enable-log": True, "console-log-level": "debug",
                        "console-pattern": "[mqttvscpd: %c] [%^%l%$] %v"},
            "mqtt": mqtt,
            "drivers": {"level1": [], "level2": drivers},
        }
        with open(rig.path("mqttvscpd.json"), "w") as handle:
            json.dump(config, handle)

        sub = subprocess.Popen(["mosquitto_sub", "-h", "127.0.0.1", "-p", str(broker_port), "-v",
                                "-t", base_topic + "/#"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               text=True)
        rig.processes.append(sub)
        time.sleep(0.3)

        daemon = rig.spawn([os.path.abspath(ARGS.mqttvscpd), "-s", "-r", rig.folder, "-c", rig.path("mqttvscpd.json")],
                           "mqttvscpd.log")
        time.sleep(2)
        self.assertIsNone(daemon.poll(), "mqttvscpd stopped after loading the driver (rc={}), see {}".format(
            daemon.returncode, rig.path("mqttvscpd.log")))
        rig.feed()

        events = []
        lines = []
        reader = threading.Thread(target=lambda: lines.extend(iter(sub.stdout.readline, "")), daemon=True)
        reader.start()
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline and len(events) < 10:
            time.sleep(0.2)
            events = [line for line in list(lines)
                      if "/{}/".format(CLASS_MEASUREMENT_STR) in line.split(" ", 1)[0]]
        self.assertGreaterEqual(len(events), 10, "no measurement events on the broker, see " + rig.folder)
        messages = [json.loads(line.split(" ", 1)[1]) for line in events]
        for msg in messages:
            self.assertEqual(CLASS_MEASUREMENT_STR, msg["class"])
            self.assertTrue(msg["guid"].upper().startswith(DRIVER_GUID[:-6]), msg["guid"])
        values = [msg["measurement"]["value"] for msg in messages
                  if msg["type"] == 13 and msg["measurement"]["sensorindex"] == 0]
        self.assertTrue(values, "no energy out measurement")
        self.assertAlmostEqual(float(ENERGY_OUT), float(values[0]), places=3)

        self.assertIsNone(daemon.poll(), "mqttvscpd stopped")
        self.assertDriverLogged()
        with open(rig.path("mqttvscpd.log")) as handle:
            before = len(handle.read())
        time.sleep(0.5)
        rc = stop(daemon)
        with open(rig.path("mqttvscpd.log")) as handle:
            daemon_log = handle.read()
        self.assertEqual(0, rc, "mqttvscpd did not stop cleanly (rc={}), see {}".format(rc, rig.path("mqttvscpd.log")))
        # The daemon must still log after the driver was loaded
        self.assertGreater(len(daemon_log), before, "mqttvscpd logged nothing while stopping")


def main():
    global ARGS
    parser = argparse.ArgumentParser()
    parser.add_argument("--driver", required=True, help="path to libvscpl2drv-energy-p1.so")
    parser.add_argument("--vscpd", help="path to the vscp-tcpip-daemon executable (vscpd)")
    parser.add_argument("--mqttvscpd", help="path to the vscp-mqtt-daemon executable (mqttvscpd)")
    parser.add_argument("--keep", action="store_true", help="keep the temporary folder with the logs")
    ARGS, rest = parser.parse_known_args()
    unittest.main(argv=[sys.argv[0]] + rest, verbosity=2)


if __name__ == "__main__":
    main()
