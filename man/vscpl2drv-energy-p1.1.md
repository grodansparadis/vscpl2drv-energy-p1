% VSCPL2DRV-ENERGY-P1(1) VSCP Level II driver
% Åke Hedman, Grodans Paradis AB
% December 2026

# NAME

vscpl2drv-energy-p1 - read a smart electricity meter's P1 port

# SYNOPSIS

**libvscpl2drv-energy-p1.so** (Linux), **vscpl2drv-energy-p1.dll** (Windows), **libvscpl2drv-energy-p1.dylib** (macOS)

A VSCP Level II driver, loaded by a VSCP daemon (vscp-tcpip-daemon, **vscpd**(8), or vscp-mqtt-daemon, **mqttvscpd**(8)). It is configured with a JSON file, whose path is **path-config** in the daemon's driver entry.

# DESCRIPTION

The driver reads the telegrams of an electricity meter with a P1 port (DSMR 4.0 or later, the HAN port in Sweden) from a serial port. It checks the CRC of each telegram and drops one whose CRC is wrong or missing. For every line that starts with the **token** (OBIS code) of a configured item, it takes the value and unit from the last "(...)" of the line, multiplies the value by the item's **factor**, and sends a measurement event: CLASS2.MEASUREMENT_STR (1040), CLASS2.MEASUREMENT_FLOAT (1060) or CLASS1.MEASUREMENT (10). Alarms send CLASS1.ALARM events when a value passes a limit.

# DAEMON CONFIGURATION

In */etc/vscp/vscpd.json* (or */etc/vscp/mqttvscpd.json*), in the **level2** list of **drivers**:

```
{
  "enable": true,
  "name": "energy-p1",
  "path-driver": "/var/lib/vscp/drivers/level2/libvscpl2drv-energy-p1.so",
  "path-config": "/etc/vscp/energyp1.json",
  "guid": "FF:FF:FF:FF:FF:FF:FF:F5:E1:00:00:00:00:00:00:00"
}
```

The least significant byte of the GUID is replaced by the **guid-lsb** of each item.

# CONFIGURATION FILE

```
{
  "debug": false,
  "serial": { "port": "/dev/ttyUSB0", "baudrate": 115200, "bits": 8,
              "parity": "N", "stopbits": 1, "hwflowctrl": false,
              "swflowctrl": false, "dtr-on-start": true },
  "logging": { "file-log-enable": true, "file-log-level": "info",
               "file-log-path": "/var/log/vscp/vscpl2drv-energyp1.log" },
  "items": [
    { "token": "1-0:21.7.0", "description": "Active power out L1",
      "vscp-class": 1040, "vscp-type": 14, "sensorindex": 8, "guid-lsb": 8,
      "zone": 0, "subzone": 0, "factor": 1000, "units": { "kW": 0 },
      "store": "active_power_out_l1" }
  ],
  "alarms": [
    { "type": "on", "variable": "active_power_out_l1", "op": ">",
      "value": 5000, "one-shot": true, "alarm-byte": 1, "zone": 0, "subzone": 0 },
    { "type": "off", "variable": "active_power_out_l1", "op": "<",
      "value": 4500, "alarm-byte": 1, "zone": 0, "subzone": 0 }
  ]
}
```

**debug**
:   Logs a line when the driver starts to read the meter.

**write**
:   Not used.

**serial**
:   The serial port of the P1 cable and its settings. **dtr-on-start** sets DTR when the port is opened, which some cables need.

**logging**
:   The driver's own log: **console-enable**, **console-level**, **console-pattern**, **file-log-enable**, **file-log-level** (off, critical, error, warn, info, debug, trace), **file-log-path**, **file-log-pattern**, **file-log-max-size**, **file-log-max-files**.

**items**
:   For each value: **token** (the OBIS code at the start of the line), **description**, **vscp-class** (10, 1040 or 1060; other classes are ignored), **coding** (class 10: string or float), **vscp-type**, **sensorindex**, **guid-lsb**, **zone**, **subzone**, **factor**, **units** (the meter's unit text and the VSCP unit code to send; a unit not listed is sent as 0) and **store** (a name for alarms).

**alarms**
:   **type** on (sends Alarm occurred) or off (sends Alarm reset), **variable** (a **store** name), **op** (>, <, >=, <=, == or !=, as *value op limit*), **value** (the limit), **one-shot**, **alarm-byte**, **zone**, **subzone** (the three data bytes of the event). An on and an off alarm for the same variable work as a pair: the alarm starts with the on condition and is reset once when the off condition becomes true.

# FILES

*/var/lib/vscp/drivers/level2/libvscpl2drv-energy-p1.so*
:   The driver (Linux).

*/usr/share/vscpl2drv-energy-p1/energyp1.json*
:   A sample configuration, for the meters of Ellevio.

# SEE ALSO

**vscpd**(8), **mqttvscpd**(8)

The manual: <https://grodansparadis.github.io/vscpl2drv-energy-p1>

The source code: <https://github.com/grodansparadis/vscpl2drv-energy-p1>

The VSCP specification: <https://grodansparadis.github.io/vscp-doc-spec>

# COPYRIGHT

Copyright 2000-2026 Åke Hedman, Grodans Paradis AB. See the LICENSE file of the driver.
