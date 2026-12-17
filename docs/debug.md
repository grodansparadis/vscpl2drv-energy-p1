# Test and debug

## The driver's log

Set `file-log-level` to `trace` in the [driver's configuration](./configure.md) and restart the daemon. The log (`/var/log/vscp/vscpl2drv-energyp1.log` in the sample) then shows:

* that the serial port was opened, or why not;
* every telegram line, and every match with an item;
* every event sent;
* telegrams dropped because of a wrong or missing CRC.

No lines at all mean the meter sends nothing: check the cable, `dtr-on-start`, and that the daemon's user may open the port.

## Read the port by hand

Stop the daemon, so the port is free, and read it with a terminal program:

```bash
sudo apt install picocom
picocom -b 115200 /dev/ttyUSB0
```

A DSMR 4 or 5 meter shows a telegram every second or ten seconds: a header line starting with `/`, the value lines, and `!` with a four-digit CRC at the end. Exit with Ctrl-A Ctrl-X.

## The test program

The `test` folder has a program that runs the driver's parser on a file with captured telegrams instead of a serial port. It checks the CRC of each telegram and prints every value it matched:

```bash
cmake -S test -B build-test
cmake --build build-test
cd test
../build-test/test ../debug/linux/energyp1.json ../python/hanp1_1.data
```

It exits with status 2 if a telegram has a wrong CRC. Capture telegrams of your own meter with the terminal program above, or with `cat /dev/ttyUSB0 > my-meter.data`, and run the test program on them to check your items.

## A virtual serial port

`socat` makes a pair of connected virtual serial ports. Let the driver read one and write telegrams to the other:

```bash
socat PTY,link=/tmp/ttyP1-driver,raw,echo=0 PTY,link=/tmp/ttyP1-meter,raw,echo=0 &
# set "port": "/tmp/ttyP1-driver" in the driver's configuration, start the daemon, then:
cat python/hanp1_1.data > /tmp/ttyP1-meter
```

The baud rate and other serial settings don't matter on a virtual port. `python/simp1.py` in the repository sends telegrams like a meter, on `/dev/ttyS10` (change the port in the script).

## Test in the daemons

`test/daemons/test_daemons.py` loads the built driver in vscp-tcpip-daemon and vscp-mqtt-daemon, two instances in each: one reads a virtual serial port fed with `python/hanp1_1.data`, the other has no meter. It checks that the measurement events reach a TCP/IP client and an MQTT subscriber with the right GUIDs and values, that the driver writes its own log, and that each daemon stops cleanly. It needs socat, PyNaCl, mosquitto and mosquitto_sub.

```bash
python3 test/daemons/test_daemons.py --driver build/libvscpl2drv-energy-p1.so \
    --vscpd ../vscp-tcpip-daemon/build/bin/vscpd \
    --mqttvscpd ../vscp-mqtt-daemon/build/mqttvscpd
```

[filename](./bottom-copyright.md ':include')
