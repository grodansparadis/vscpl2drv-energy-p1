# vscpl2drv-energy-p1

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Linux](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-linux.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-linux.yml?query=branch%3Amain+is%3Asuccess)
[![macOS](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-macos.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-macos.yml?query=branch%3Amain+is%3Asuccess)
[![Windows](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-windows.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-windows.yml?query=branch%3Amain+is%3Asuccess)
[![Raspberry Pi arm64](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-arm64.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-arm64.yml?query=branch%3Amain+is%3Asuccess)
[![Raspberry Pi armhf](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-armhf.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-armhf.yml?query=branch%3Amain+is%3Asuccess)
[![PDF manual](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/docs-pdf.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/docs-pdf.yml?query=branch%3Amain)

<img src="https://github.com/grodansparadis/vscp-logo/blob/master/logo_100.png?raw=true" width="100">

**Documentation:** <https://grodansparadis.github.io/vscpl2drv-energy-p1/>

* **Available for**: Linux (also Raspberry Pi, 32- and 64-bit), Windows, macOS
* **Driver Linux**: libvscpl2drv-energy-p1.so
* **Driver Windows**: vscpl2drv-energy-p1.dll
* **Driver macOS**: libvscpl2drv-energy-p1.dylib

A VSCP Level II driver that reads an electricity meter with a P1 port ([DSMR 5.0.2 P1](https://www.netbeheernederland.nl/_upload/Files/Slimme_meter_15_a727fce1f1.pdf), the HAN port in Sweden) over a serial cable and sends its readings as VSCP measurement events. It works in the [VSCP daemon](https://github.com/grodansparadis/vscp-tcpip-daemon) and the [VSCP MQTT daemon](https://github.com/grodansparadis/vscp-mqtt-daemon). Live data from the driver, reading an Ellevio meter, is [here](https://demo.vscp.org/power.html).

## Documentation

* **The manual:** <https://grodansparadis.github.io/vscpl2drv-energy-p1>
* **As a PDF:** [vscpl2drv-energy-p1.pdf](https://github.com/grodansparadis/vscpl2drv-energy-p1/releases/download/docs-latest/vscpl2drv-energy-p1.pdf). Every release also has the PDF of its own version.
* **Man page:** `man vscpl2drv-energy-p1`

## Install

[Releases](https://github.com/grodansparadis/vscpl2drv-energy-p1/releases) have packages for Linux (deb, rpm, tar.gz, zip), Raspberry Pi (arm64 and armhf deb, for Raspberry Pi OS bookworm and trixie), macOS and Windows, with SHA256 checksums. See [Install the driver](https://grodansparadis.github.io/vscpl2drv-energy-p1/#/install).

## Build

The VSCP sources are fetched with CMake's FetchContent, at the commit named in `cmake/vscp-sources.cmake`.

```bash
sudo apt install build-essential cmake git libexpat1-dev libssl-dev pandoc
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

Windows (Visual Studio 2022 and vcpkg) and macOS are described in [Build the driver from source](https://grodansparadis.github.io/vscpl2drv-energy-p1/#/build).

## Changes

See [README_CHANGES.md](README_CHANGES.md).

## License

MIT, see [LICENSE](LICENSE).
