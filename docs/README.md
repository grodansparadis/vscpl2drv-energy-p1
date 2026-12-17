# vscpl2drv-energy-p1

* **Available for**: Linux (also Raspberry Pi, 32- and 64-bit), Windows, macOS
* **Driver Linux**: libvscpl2drv-energy-p1.so
* **Driver Windows**: vscpl2drv-energy-p1.dll
* **Driver macOS**: libvscpl2drv-energy-p1.dylib

A VSCP Level II driver that reads an electricity meter with a P1 port and sends its readings as VSCP measurement events.

P1 is the customer port of smart electricity meters that follow the Dutch DSMR standard ([DSMR 5.0.2 P1](https://www.netbeheernederland.nl/_upload/Files/Slimme_meter_15_a727fce1f1.pdf)). It is used in the Netherlands, Belgium, Sweden (where it is called the HAN port) and other countries. The meter sends a telegram every second or every ten seconds: one line per value, each with an OBIS code (the *token*), the value and its unit:

```
1-0:1.8.0(00040649.246*kWh)
1-0:21.7.0(0000.424*kW)
1-0:32.7.0(237.5*V)
```

The driver reads the telegrams from a serial port, checks the CRC of each telegram, and for every line that matches a configured [measurement item](./items.md) sends a measurement event with the value, the unit, a sensor index, a zone and a subzone. [Alarms](./alarms.md) can be sent when a value passes a limit.

The driver works in both VSCP daemons:

* **vscp-tcpip-daemon** (`vscpd`): the events go to the clients of the daemon's interfaces.
* **vscp-mqtt-daemon** (`mqttvscpd`): the events are published on an MQTT broker.

A meter is connected with a P1 cable: a USB serial adapter with an inverted RX line, often sold as a "P1 cable" or "HAN cable". The VSCP [smart HAN port interface](https://github.com/grodansparadis/vscp-smart-han-port-interface) is a node that reads the port itself and sends the events over WiFi; this driver is for a meter cabled to the computer that runs the daemon.

## The manual

* [Install the driver](./install.md) from a package
* [Build the driver from source](./build.md) on Linux, Raspberry Pi, Windows and macOS
* [Add the driver to a daemon](./daemon.md)
* [Configure the driver](./configure.md): serial port and logging
* [Measurement items](./items.md): which lines become which events
* [Alarms](./alarms.md)
* [Use the driver](./using.md): Node-RED, MQTT and live data
* [Test and debug](./debug.md)

The manual is also available [as a PDF](https://github.com/grodansparadis/vscpl2drv-energy-p1/releases/download/docs-latest/vscpl2drv-energy-p1.pdf), and each release has the PDF of its own version.

## Source and license

The source is at <https://github.com/grodansparadis/vscpl2drv-energy-p1>. The driver is licensed under the MIT license. Changes are listed in [README_CHANGES.md](https://github.com/grodansparadis/vscpl2drv-energy-p1/blob/main/README_CHANGES.md).

[filename](./bottom-copyright.md ':include')
