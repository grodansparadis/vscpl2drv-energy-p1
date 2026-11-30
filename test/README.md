# Test code

This is test/debug code for the energy P1 level II driver

The test executable loads the driver's JSON configuration and starts its normal
worker thread with a captured P1 telegram file instead of the configured serial
port. The worker validates each frame and calls `doWork`; matched measurements
are then written in a compact form to standard output. Every occurrence is
printed, including repeated items from later frames. CRC failures are reported
on standard error and cause exit status 2. Each valid telegram starts with a
numbered `--- telegram N ---` separator. The final summary includes the worker
parsing time in milliseconds.

```sh
./test ../../debug/linux/energyp1.json ../../python/hanp1_1.data
```

```sh
./test ../../debug/linux/energyp1.json ../../python/hanp1_1-crc-fault.data
```


## The driver in the VSCP daemons

`daemons/test_daemons.py` loads the built driver in vscp-tcpip-daemon and in
vscp-mqtt-daemon, twice in each: one instance reads a virtual serial port
(socat) fed with `python/hanp1_1.data`, the other has no meter. It checks
that the measurement events reach a tcp/ip client of vscp-tcpip-daemon and an
MQTT subscriber of vscp-mqtt-daemon with the right GUID and values, that the
driver logs to its own file, and that each daemon stops cleanly. It needs
socat, PyNaCl, mosquitto and mosquitto_sub; a daemon that is not given is
skipped.

```sh
python3 test/daemons/test_daemons.py --driver build/libvscpl2drv-energy-p1.so \
    --vscpd ../vscp-tcpip-daemon/build/bin/vscpd \
    --mqttvscpd ../vscp-mqtt-daemon/build/mqttvscpd
```

Add `--keep` to keep the temporary folder with the daemon, driver and broker
logs.
