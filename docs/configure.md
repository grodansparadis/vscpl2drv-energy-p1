# Configure the driver

The driver reads its configuration from the JSON file given in `path-config` when the daemon opens it. A sample, made for the meters of the Swedish grid company Ellevio, is installed as `/usr/share/vscpl2drv-energy-p1/energyp1.json` and is [in the repository](https://github.com/grodansparadis/vscpl2drv-energy-p1/blob/main/resources/linux/energyp1.json). Copy it to `/etc/vscp/energyp1.json` and change it there.

The driver needs a meter that ends each telegram with a CRC, as DSMR 4.0 and later do. It checks the CRC and drops a telegram whose CRC is wrong or missing, so older meters (DSMR 2.2 and 3, 9600 baud `7E1`) are not supported.

The file has these parts:

```json
{
  "write": false,
  "debug": false,
  "serial": { ... },
  "logging": { ... },
  "items": [ ... ],
  "alarms": [ ... ]
}
```

* `serial` and `logging` are described below.
* `items` say which telegram lines become which events: see [Measurement items](./items.md).
* `alarms` send alarm events when a value passes a limit: see [Alarms](./alarms.md).

## write

Not used. The driver only reads the meter and does not change its configuration at run time, so the file can stay in `/etc/vscp`, readable by the daemon.

## debug

`true` logs a line when the driver starts to read the meter; it has no other effect now. To see every telegram line and every match, set the log level to `trace` instead.

## serial

```json
"serial": {
  "port": "/dev/ttyUSB0",
  "baudrate": 115200,
  "bits": 8,
  "parity": "N",
  "stopbits": 1,
  "hwflowctrl": false,
  "swflowctrl": false,
  "dtr-on-start": true
}
```

| Setting | |
| --- | --- |
| `port` | The serial port of the P1 cable: `/dev/ttyUSB0` on Linux, `COM3` on Windows, `/dev/cu.usbserial-...` on macOS. On Linux a udev rule can give the cable a fixed name, such as `/dev/electric_meter`, see below. |
| `baudrate` | 115200 for DSMR 4 and 5 meters. |
| `bits` | 8 for DSMR 4 and 5 (`8N1`). |
| `parity` | `N` (none), `E` (even) or `O` (odd). |
| `stopbits` | 1 or 2. |
| `hwflowctrl` | `true` for RTS/CTS flow control. Normally `false`. |
| `swflowctrl` | `true` for XON/XOFF flow control. Normally `false`. |
| `dtr-on-start` | `true` sets DTR when the port is opened. Some P1 cables power the meter's request line from DTR, and the meter only sends while it is set. |

A udev rule for a fixed name, in `/etc/udev/rules.d/99-p1.rules` (find the ids of your cable with `lsusb`):

```
SUBSYSTEM=="tty", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6001", SYMLINK+="electric_meter", GROUP="dialout", MODE="0660"
```

## logging

The driver has its own log, to a file, to the console, or both. The console log is only seen when the daemon runs in the foreground.

```json
"logging": {
  "console-enable": false,
  "console-level": "info",
  "console-pattern": "[vscpl2drv-energyp1 %c] [%^%l%$] %v",
  "file-log-enable": true,
  "file-log-level": "info",
  "file-log-path": "/var/log/vscp/vscpl2drv-energyp1.log",
  "file-log-pattern": "[vscpl2drv-energyp1: %c] [%^%l%$] %v",
  "file-log-max-size": 50000,
  "file-log-max-files": 7
}
```

| Setting | |
| --- | --- |
| `console-enable` | `true` to log to the console. |
| `console-level` | `off`, `critical`, `error`, `warn`, `info`, `debug` or `trace`. |
| `console-pattern` | The [spdlog pattern](https://github.com/gabime/spdlog/wiki/3.-Custom-formatting) of a console line. |
| `file-log-enable` | `true` to log to a file. |
| `file-log-level` | As `console-level`. `trace` logs every telegram line and every match. |
| `file-log-path` | The log file. The daemon's user must be able to write it. |
| `file-log-pattern` | The spdlog pattern of a line in the file. |
| `file-log-max-size` | The size in bytes at which the file is rotated. |
| `file-log-max-files` | How many rotated files are kept. |

[filename](./bottom-copyright.md ':include')
