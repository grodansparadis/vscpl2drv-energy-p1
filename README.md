# vscpl2drv-energy-p1

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Linux](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-linux.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-linux.yml?query=branch%3Amain+is%3Asuccess)
[![macOS](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-macos.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-macos.yml?query=branch%3Amain+is%3Asuccess)
[![Windows](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-windows.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-windows.yml?query=branch%3Amain+is%3Asuccess)
[![Raspberry Pi arm64](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-arm64.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-arm64.yml?query=branch%3Amain+is%3Asuccess)
[![Raspberry Pi armhf](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-armhf.yml/badge.svg?branch=main)](https://github.com/grodansparadis/vscpl2drv-energy-p1/actions/workflows/build-raspberry-pi-armhf.yml?query=branch%3Amain+is%3Asuccess)

![VSCP Logo](https://github.com/grodansparadis/vscp-logo/blob/master/logo_100.png)

    Available for: Linux, macOS, Windows
    Driver Linux: vscpl2drv-energy-p1.so
    Driver macOS: vscpl2drv-energy-p1.dylib
    Driver Windows: vscpl2drv-energy-p1.dll

A driver that read data from a [DSMR V5.0.2 P1](https://www.netbeheernederland.nl/_upload/Files/Slimme_meter_15_a727fce1f1.pdf) energy meter and translate metering to relevant VSCP events.

[Live data from this driver](https://grodansparadis.com/wordpress/wp-admin/post.php?post=5276&action=edit) using an Ellevio electric meter.

## Versioning

Versions use `YY.month.patch` in UTC, with a two-digit year. Each push to `main` increments the
patch, or resets it to zero on the first push in a new month. GitHub Actions
commits the updated `src/version.h` and builds that versioned commit. The
workflow needs permission to push to `main`; branch protection must allow the
GitHub Actions bot to do so. Pushes to other branches and pull requests do not
change the version.

The packed `VSCPGetVersion` API retains four 8-bit fields: the two-digit year,
the month, the patch and a reserved build field. The patch is limited to 255;
the version update fails explicitly if it would overflow. The calendar scheme
supports years 2000 through 2099.

## Install the driver on Linux
You can install the driver using the debian package with

> sudo apt install ./vscpl2drv-energy-p1_x.y.z.deb

the driver will be installed to /var/lib/vscp/drivers/level2

After installing the driver you need to add it to the configuration of the VSCP daemon you use: */etc/vscp/vscpd.json* for vscp-tcpip-daemon or */etc/vscp/mqttvscpd.json* for vscp-mqtt-daemon. See the *configuration* section below.

You also need to set up a configuration file for the driver. If you don't need to dynamically edit the content of this file a good and safe location for this is in the */etc/vscp/* folder alongside the VSCP daemon configuration file.

If you need to do dynamic configuration we recommend that you create the file in the */var/vscp/vscpl2drv-energy-p1.so*

A sample configuration file is make available in */usr/share/vscpl2drv-energy-p1.so* after installation.

## Install the driver on Windows
tbd

## How to build the driver on Linux

- git clone https://github.com/grodansparadis/vscpl2drv-energy-p1.git
- sudo apt install pandoc           (comment: optional)
- sudo apt install build-essential
- sudo apt install cmake
- sudo apt install libexpat-dev
- sudo apt install libssl-dev
- sudo apt install libcurl4-openssl-dev
- sudo apt install rpm              (comment: only if you want to create install packages)
- cd vscpl2drv-energy-p1
- mkdir build
- cd build
- cmake ..
- make
- make install
- sudo cpack ..                     (comment: only if you want to create install packages)


Install of pandoc is only needed if man pages needs to be rebuilt. This is normally already done and available in the repository.

```
git clone https://github.com/grodansparadis/vscpl2drv-energy-p1.git
cd vscpl2drv-energy-p1
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
sudo cmake --install build
```

Default install folder when you build from source is */usr/local/lib*. You can change this with *-DCMAKE_INSTALL_PREFIX* in the configure step. For example *-DCMAKE_INSTALL_PREFIX=/usr* to install to */usr/lib* as the debian install

### Dependencies fetched at configure time

The first CMake configure downloads the VSCP sources and the header-only
libraries the driver needs (nlohmann/json, spdlog, mustache) with
FetchContent, so network access is required. The VSCP commit is pinned in
[cmake/vscp-sources.cmake](cmake/vscp-sources.cmake); the other libraries use
the versions that VSCP pins.

To build against a local vscp checkout instead, add
*-DFETCHCONTENT_SOURCE_DIR_VSCP_SOURCES=/path/to/vscp* to the configure
command. To reconfigure without network access after a first successful
download, add *-DFETCHCONTENT_FULLY_DISCONNECTED=ON*.

You need build-essentials and git installed on your system

>sudo apt update && sudo apt -y upgrade
>sudo apt install build-essential git

## How to build the driver on Windows

### Install the vcpkg package manager

You need the vcpkg package manager on windows. Install it with

```bash
git clone https://github.com/microsoft/vcpkg.git
```

then go into the folder

```bash
cd vcpkg
```

Run the vcpkg bootstrapper command

```bash
bootstrap-vcpkg.bat
```

The process is described in detail [here](https://docs.microsoft.com/en-us/cpp/build/install-vcpkg?view=msvc-160&tabs=windows)

To [integrate with Visual Studio](https://docs.microsoft.com/en-us/cpp/build/integrate-vcpkg?view=msvc-160) run

```bash
vcpkg integrate install
```

Install the required libs

```bash
vcpkg install pthread:x64-windows
vcpkg install expat:x64-windows
vcpkg install openssl:x64-windows
```

Full usage is describe [here](https://docs.microsoft.com/en-us/cpp/build/manage-libraries-with-vcpkg?view=msvc-160&tabs=windows)

### Get the source

You need to checkout the main repository code 

```bash
git clone https://github.com/grodansparadis/vscpl2drv-energy-p1.git
```

### Build the driver

Build as usual but use

```bash
cd vscpl2drv-energy-p1
mkdir build
cd build
cmake .. -CMAKE_BUILD_TYPE=Release|Debug -DCMAKE_TOOLCHAIN_FILE=E:\src\vcpkg\scripts\buildsystems\vcpkg.cmake
```

The **CMAKE_TOOLCHAIN_FILE** path may be different in your case

Note that *Release|Debug* should be either *Release* or *Debug*

The windows build files can now be found in the build folder and all needed files to run the project can  after build - be found in build/release or build/Debug depending on CMAKE_BUILD_TYPE setting.

Building and configuration is simplified with VS Code installed. Configure/build/run can be done (se lower toolbar). Using VS Code it ,ay be useful to add

```json
"cmake.configureSettings": {
   "CMAKE_BUILD_TYPE": "${buildType}"
}
``` 

to your settings.json file.

To build at the command prompt use

```bash
msbuild vscp-works-qt.sln
```

Note that you must have a *developer command prompt*

### Build deploy packages 

Install NSIS from [this site](https://sourceforge.net/projects/nsis/).

Run 

```bash
cpack ...
```
 
in the build folder.

## How to build the driver on macOS

Install the build dependencies with Homebrew and build with CMake:

```bash
brew install cmake expat openssl@3
git clone https://github.com/grodansparadis/vscpl2drv-energy-p1.git
cd vscpl2drv-energy-p1
cmake --preset macos-release
cmake --build --preset macos-release
```

## Continuous integration

Each platform has its own GitHub Actions workflow, run on every push and
pull request: Linux, macOS, Windows, and Raspberry Pi arm64 and armhf (cross
built). Each run uploads the platform's install package as a workflow
artifact. The build badges at the top of this file show the status on `main`
and link to the successful runs, where the packages can be downloaded.

Each artifact also contains a `SHA256SUMS` file with the SHA-256 checksum of
every package in it. After downloading and unpacking an artifact, check the
packages with:

```bash
sha256sum -c SHA256SUMS
```

On macOS use `shasum -a 256 -c SHA256SUMS`.

### Download the latest packages

`scripts/download-artifacts.sh` downloads the packages from the newest
successful build on `main` and checks them against `SHA256SUMS`. It needs the
[GitHub CLI](https://cli.github.com), signed in with `gh auth login`, because
GitHub only serves workflow artifacts to signed-in users. Artifacts are kept
for 90 days.

```bash
scripts/download-artifacts.sh                         # all platforms into ./artifacts
scripts/download-artifacts.sh -o /tmp/p1 linux raspberry-pi-arm64
scripts/download-artifacts.sh -b development macos    # another branch
```

Platforms are `linux`, `macos`, `windows`, `raspberry-pi-arm64` and
`raspberry-pi-armhf`. The script exits with an error if a platform has no
successful build or a checksum doesn't match.

The workflows share their build steps through
`.github/workflows/reusable-build-native.yml` and
`.github/workflows/reusable-build-raspberry-pi.yml`.



## Configuration

### Linux

#### VSCP daemon driver config

The driver works the same with both VSCP daemons:

- **vscp-tcpip-daemon** (`vscpd`). The measurement events go to the clients of the daemon's tcp/ip interface.
- **vscp-mqtt-daemon** (`mqttvscpd`). The measurement events are published on the MQTT broker set in the driver's `mqtt` block.

Both daemons have the driver in the `level2` array of the `drivers` object in their JSON configuration file, with the same settings. The tcpip daemon's file is usually */etc/vscp/vscpd.json* and the mqtt daemon's */etc/vscp/mqttvscpd.json*.

vscp-tcpip-daemon:

```json
"drivers": {
  "level2": [
    {
      "enable": true,
      "name": "energy-p1",
      "path-driver": "/var/lib/vscp/drivers/level2/libvscpl2drv-energy-p1.so",
      "path-config": "/etc/vscp/energyp1.json",
      "guid": "FF:FF:FF:FF:FF:FF:FF:F5:E1:00:00:00:00:00:00:00"
    }
  ]
}
```

vscp-mqtt-daemon. The entry is the same, plus an `mqtt` block for the driver's own connection to the broker. The block has the same format as the daemon's own `mqtt` block. Here the events are published as JSON on `vscp/{{guid}}/{{class}}/{{type}}`:

```json
"drivers": {
  "level2": [
    {
      "enable": true,
      "name": "energy-p1",
      "path-driver": "/var/lib/vscp/drivers/level2/libvscpl2drv-energy-p1.so",
      "path-config": "/etc/vscp/energyp1.json",
      "guid": "FF:FF:FF:FF:FF:FF:FF:F5:E1:00:00:00:00:00:00:00",
      "mqtt": {
        "host": "localhost",
        "port": 1883,
        "user": "",
        "password": "",
        "clientid": "",
        "publish-format": "json",
        "bjsonmeasurementblock": true,
        "subscribe": [],
        "publish": [
          { "topic": "vscp/{{guid}}/{{class}}/{{type}}", "qos": 0, "retain": false, "format": "json" }
        ]
      }
    }
  ]
}
```

##### enable
Set to true to load the driver.

##### name
The name of the driver, used in log messages and by the daemon's interfaces.

##### path-driver
Path to the driver library. The packages install it in */var/lib/vscp/drivers/level2/*.

##### path-config
Path to the driver's own configuration file, described below.

##### guid
All level II drivers must have a unique GUID. The two least significant bytes should be zero. The driver puts the `guid-lsb` of each measurement item in the least significant byte. Read more about GUIDs [here](https://grodansparadis.github.io/vscp-doc-spec/#/./vscp_globally_unique_identifiers).

##### The same driver in both daemons

The driver library is self-contained. It exports only the VSCP Level II driver API (`VSCPOpen`, `VSCPClose`, `VSCPWrite`, `VSCPRead`, `VSCPGetVersion` and `VSCPGetVendorString`). Its own logging (spdlog), JSON and VSCP helper code is never mixed with the copies in the daemon that loads it. So:

- The driver's logging settings (the `logging` block below) never change the daemon's logging, and the daemon's settings never change the driver's.
- The same build of the driver can be used with either daemon, whichever versions of spdlog and the VSCP helpers each daemon was built with.
- Errors inside the driver are logged and reported to the daemon as a failed open, read or write. They never stop the daemon.

More than one meter can be read from one daemon by adding the driver once for each meter, each with its own `name`, `guid` and configuration file. All the driver instances in one daemon share one log. It uses the `logging` settings of the instance that was opened last.

#### vscpl2drv-energy-p1 driver config

On start up the configuration is read from the path set in the driver configuration of the VSCP daemon, usually */etc/vscp/conf-file-name* and values are set from this location. If the **write** parameter is set to "true" the above location is a bad choice as the VSCP daemon will not be able to write to it. A better location is */var/lib/vscp/drivername/configure.xml* or some other writable location.

The default configuration file available in the [resources folder](https://github.com/grodansparadis/vscpl2drv-energy-p1/blob/main/resources/linux/energyp1.json) is made for the [Ellevio electrical meters](https://grodansparadis.com/wordpress/wp-admin/post.php?post=5039&action=edit) and have the following format. You can easily adopt this file to your meters format. Live data is [here](https://demo.vscp.org/power.html).

```json
{
  "write" : false,
  "debug" : true,       
  "serial": {
    "port": "/dev/electric_meter",
    "baudrate": 115200,
    "bits": 8,
    "parity": "N",
    "stopbits": 1,
    "hwflowctrl": false,
    "swflowctrl": false,
    "dtr-on-start": true
  },
  "logging": { 
    "console-enable": true,
    "console-level": "trace",    
    "console-pattern": "[vcpl2drv-energyp1 %c] [%^%l%$] %v",
    "file-log-enable": true,
    "file-log-level": "trace",
    "file-log-path" : "/var/log/vscp/vscpl2drv-energyp1.log",
    "file-log-pattern": "[vscpl2drv-energyp1: %c] [%^%l%$] %v", 
    "file-log-max-size": 50000,
    "file-log-max-files": 7
  }, 
  "items": [
    {
      "token": "1-0:1.8.0",
      "description": "Energy out",
      "vscp-class": 1040,
      "vscp-type": 13,
      "sensorindex": 0,
      "guid-lsb": 0,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
        "kWh": 1
      },
      "store": "energy_out"
    },
    {
      "token": "1-0:2.8.0",
      "description": "Energy in",
      "vscp-class": 1040,
      "vscp-type": 13,
      "sensorindex": 1,
      "guid-lsb": 1,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
        "kWh": 1
      },
      "store": "energy_in"
    },
    {
      "token": "1-0:3.8.0",
      "description": "Reactive energy out",
      "vscp-class": 1040,
      "vscp-type": 65,
      "sensorindex": 2,
      "guid-lsb": 2,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
        "kvarh": 0
      },
      "store": "reactive_energy_out"
    },
    {
      "token": "1-0:4.8.0",
      "description": "Reactive energy in",
      "vscp-class": 1040,
      "vscp-type": 65,
      "sensorindex": 3,
      "guid-lsb": 3,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
        "kvarh": 0
      },
      "store": "reactive_energy_in"
    },
    {
      "token": "1-0:1.7.0",
      "description": "Active effect out",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 4,
      "guid-lsb": 4,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_out"
    },
    {
      "token": "1-0:2.7.0",
      "description": "Active effect in",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 5,
      "guid-lsb": 5,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_in"
    },
    {
      "token": "1-0:3.7.0",
      "description": "Reactive effect out",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 6,
      "guid-lsb": 6,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_out"
    },
    {
      "token": "1-0:4.7.0",
      "description": "Reactive effect in",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 7,
      "guid-lsb": 7,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_in"
    },
    {
      "token": "1-0:21.7.0",
      "description": "Active effect out L1",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 8,
      "guid-lsb": 8,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_out_l1"
    },
    {
      "token": "1-0:41.7.0",
      "description": "Active effect out L2",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 9,
      "guid-lsb": 9,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_out_l2"
    },
    {
      "token": "1-0:61.7.0",
      "description": "Active effect out L3",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 10,
      "guid-lsb": 10,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_out_l3"
    },
    {
      "token": "1-0:22.7.0",
      "description": "Active effect in L1",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 11,
      "guid-lsb": 11,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_in_l1"
    },
    {
      "token": "1-0:42.7.0",
      "description": "Active effect in L2",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 12,
      "guid-lsb": 12,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_in_l1"
    },
    {
      "token": "1-0:62.7.0",
      "description": "Active effect in L3",
      "vscp-class": 1040,
      "vscp-type": 14,
      "sensorindex": 13,
      "guid-lsb": 13,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kW": 0
      },
      "store": "active_effect_in_l3"
    },
    {
      "token": "1-0:23.7.0",
      "description": "Reactive effect out L1",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 14,
      "guid-lsb": 14,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_out_l1"
    },
    {
      "token": "1-0:43.7.0",
      "description": "Reactive effect out L2",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 15,
      "guid-lsb": 15,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_out_l2"
    },
    {
      "token": "1-0:63.7.0",
      "description": "Reactive effect out L3",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 16,
      "guid-lsb": 16,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_out_l3"
    },
    {
      "token": "1-0:24.7.0",
      "description": "Reactive effect in L1",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 17,
      "guid-lsb": 17,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_in_l1"
    },
    {
      "token": "1-0:44.7.0",
      "description": "Reactive effect in L2",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 18,
      "guid-lsb": 18,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_in_l2"
    },
    {
      "token": "1-0:64.7.0",
      "description": "Reactive effect in L3",
      "vscp-class": 1040,
      "vscp-type": 64,
      "sensorindex": 19,
      "guid-lsb": 19,
      "zone": 0,
      "subzone": 0,
      "factor": 1000,
      "units": {
        "kvar": 0
      },
      "store": "reactive_effect_in_l3"
    },
    {
      "token": "1-0:32.7.0",
      "description": "Voltage L1",
      "vscp-class": 1040,
      "vscp-type": 16,
      "sensorindex": 20,
      "guid-lsb": 20,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
          "V": 0 
      },
      "store": "voltage_l1"
    },
    {
      "token": "1-0:52.7.0",
      "description": "Voltage L2",
      "vscp-class": 1040,
      "vscp-type": 16,
      "sensorindex": 21,
      "guid-lsb": 21,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
          "V": 0 
      },
      "store": "voltage_l2"
    },
    {
      "token": "1-0:72.7.0",
      "description": "Voltage L3",
      "vscp-class": 1040,
      "vscp-type": 16,
      "sensorindex": 22,
      "guid-lsb": 22,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
          "V": 0 
      },
      "store": "voltage_l3"
    },
    {
      "token": "1-0:31.7.0",
      "description": "Current L1",
      "vscp-class": 1040,
      "vscp-type": 5,
      "sensorindex": 23,
      "guid-lsb": 23,
      "zone": 0,
      "subzone": 5,
      "factor": 1,
      "units": {
          "A": 0
      },
      "store": "current_l1"
    },
    {
      "token": "1-0:51.7.0",
      "description": "Current L2",
      "vscp-class": 1040,
      "vscp-type": 5,
      "sensorindex": 24,
      "guid-lsb": 24,
      "izone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
          "A": 0
      },
      "store": "current_l2"
    },
    {
      "token": "1-0:71.7.0",
      "description": "Current L3",
      "vscp-class": 1040,
      "vscp-type": 5,
      "sensorindex": 25,
      "guid-lsb": 25,
      "zone": 0,
      "subzone": 0,
      "factor": 1,
      "units": {
          "A": 0
      },
      "store": "current_l3"
    }
  ],
  "alarms": [
    {
      "type":"on",
      "variable": "current_l3",
      "op": ">",
      "value": 1234,
      "one-shoot": false,
      "alarm-byte":1234,
      "zone": 1234,
      "subzone": 1234
    },
    {
      "type":"off",
      "variable": "current_l3",
      "op": "<",
      "value": 1234,
      "one-shoot": false,
      "alarm-byte":1234,
      "zone": 1234,
      "subzone": 1234
    }
  ],
  "alarms": [
    {
      "type":"on",
      "variable": "current_l1",
      "op": ">",
      "value": 5.0,
      "one-shot": false,
      "alarm-byte":99,
      "zone": 1,
      "subzone": 2
    },
    {
      "type":"off",
      "variable": "current_l1",
      "op": "<",
      "value": 4.9,
      "one-shot": false,
      "alarm-byte":88,
      "zone": 1,
      "subzone": 2
    }
  ]
}

```

Actual output data from the meter is like this

![](https://i2.wp.com/www.akehedman.se/wordpress/wp-content/uploads/2021/04/Screenshot-from-2021-04-21-21-25-34.png?w=580&ssl=1)

##### write
If write is true dynamic changes to the configuration file will be possible to save dynamically to disk. That is, settings you do at runtime can be saved and be persistent. The safest place for a configuration file is in the VSCP configuration folder */etc/vscp/* but for dynamic saves are not allowed if you don't run the VSCP daemon as root (which you should not). Next best place is to use the folder */var/lib/vscp/drivername/configure.xml*. This folder is created and a default configuration is written here when the driver is installed.

If you never intend to change driver parameters during runtime consider moving the configuration file to the VSCP daemon configuration folder.

##### debug
If debug is true the driver will output extra debug information. Normally just used during development.

##### Serial

The serial block specify the serial port to use. 

- **port**: The serial port to use. Best is to use an udev rule to create a virtual serial port here to prevent the driver from having to open the port every time it is started. But _/dev/ttyUSB0_ and similar is OK to.
- **baudrate**: The baud rate to use.
- **bits**: The number of bits per byte (7/8).
- **parity**: The parity to use (N=none, E=even, O=odd).
- **stopbits**: The stopbits to use (1/2).  
- **hwflowctrl**: Set to true to use  hardware flow control.
- **swflowctrl**: Set to true to use  software flow control.
- **dtr-on-start**: Set to true to turn on DTR on start.
##### file-log-level
Set to one of "off|critical|error|warn|info|debug|trace" for log level.

##### Logging

It is possible to log to a console or a log file or to both at the same time. Console logs will only be visible when the driver is run by a non-daemon host.
##### file-log-path" : "path to log file",
Set a writable path to a file that will get log information written to that file. This can be a valuable help if things does not behave as expected.

- "console-enable": true|false - Enable console logging.
- "console-log-level": "off|critical|error|warn|info|debug|trace" - Set log level for console logging.
- "console-pattern": "pattern" - Set log pattern for console logging.

- "file-log-enable": true|false - Enable file logging.
- "file-log-level": "off|critical|error|warn|info|debug|trace" - Set log level for file logging.
- "file-log-path": "path to log file" - Set a writable path to a file that will get log information written to that file. This can be a valuable help if things does not behave as expected.
- "file-log-pattern": "pattern" - Set log pattern for file logging.
- "file-log-max-size": "size" - Set max size for log file.
- "file-log-max-files": "number" - Set max number of log files.

##### items

Items is an array of elements. They specify the translation from the P1 protocol to the VSCP event data format.

Each element is a dictionary with the following keys:

- **token**: The token to look for in the P1 protocol.
- **description**: The description of the measurement.
- **vscp-class**: The VSCP class to use for the event that will be sent.
- **vscp-type**: The VSCP type to use for the event taht will be sent.
- **sensorindex**: The sensor index to use. This is used to identify the sensor in the VSCP event. One can use one common GUID for all measurements and then use the sensor index to identify the sensor in the VSCP event. Or change the lsb byte of the GUID for each measurement value or both.
- **guid-lsb**: The GUID LSB to use. See sensorindex above.
- **izone**: The zone to use.
- **subzone**: The subzone to use.
- **factor**: The factor to use. This is used to convert the value from the P1 protocol to the VSCP event data format.
- **units**: The units to use. This is used to convert the value from the P1 protocol to the VSCP event data format. For example a power measurement is in Watts in VSCP but often given in kilowatts. In that case the factor would be 1000.
- **units**: The units to use.
- **store**: The is a name of a variable to store the value in. This is used to store the value in a variable for later use (alarms).

##### alarms
Alarms is specified as an array of elements. They define the alarms that will be triggered when the value of the measurement changes and a condition is true. The alarm that will be sent for an active alarm  is [CLASS1.ALARM, VSCP_TYPE_ALARM_ALARM](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.alarm?id=type2) and [CLASS1.ALARM,VSCP_TYPE_ALARM_RESET](https://grodansparadis.github.io/vscp-doc-spec/#/./class1.alarm?id=type13) is sent when the alarm condition no longer is valid.

- **type**: The type of alarm. Can be _on_ or _off_.
- **variable**: The variable to use (from store in items above).
- **op**: The operator to use. Can be >, <, >=, <=, ==, !=.
- **value**: The value to use for the compare.
- **one-shot**: Set to true to make the alarm one-shot. Default is to send the alarm on every report from the p1 device.
- **alarm-byte**: The alarm byte (byte 0) to use for the alarm event.
- **zone**: The zone to use for the alarm event.
- **subzone**: The subzone to use for the alarm event.

## Using the vscpl2drv-energy-p1 driver

A video is here for metering in Belgium https://www.youtube.com/watch?v=6omi6Kms-ns that will give a good overview that is valid for other countries also. You can even use Tasmota for this https://tasmota.github.io/docs/P1-Smart-Meter/. However note there are some differences between meters.

I have a write up [here](https://grodansparadis.com/wordpress/wp-admin/post.php?post=5039&action=edit) about our setup. 

Below is a node-red flow that shows gauges and a diagrams for the active effect for the three phases L1,L2 and L3.

```json
[{"id":"292e3baf010b82a6","type":"mqtt in","z":"38061fa379e39e86","name":"Active effect out L1","topic":"vscp/25:00:00:00:00:00:00:00:00:00:00:00:08:0D:00:08/1040/14/8/8","qos":"2","datatype":"json","broker":"5438645a.6577cc","nl":false,"rap":true,"rh":0,"x":170,"y":400,"wires":[["37063deaf5482572","d3e6b0d664bcc542","3d525d7c9397cf8d"]]},{"id":"0b886f663d86c6f2","type":"ui_gauge","z":"38061fa379e39e86","name":"Active effect out  L1","group":"b34740c6.f1cb58","order":9,"width":"6","height":"5","gtype":"gage","title":"Active effect out  L1","label":"kW","format":"{{value}}","min":0,"max":"6","colors":["#00b500","#e6e600","#ca3838"],"seg1":"3","seg2":"5","x":570,"y":360,"wires":[]},{"id":"37063deaf5482572","type":"function","z":"38061fa379e39e86","name":"","func":"msg.value =  parseFloat(msg.payload.measurement.value/1000).toFixed(3);\nreturn msg;","outputs":1,"noerr":0,"initialize":"","finalize":"","libs":[],"x":360,"y":360,"wires":[["0b886f663d86c6f2"]]},{"id":"328bfc97ab4e3d72","type":"mqtt in","z":"38061fa379e39e86","name":"Active effect out  L2","topic":"vscp/25:00:00:00:00:00:00:00:00:00:00:00:08:0D:00:09/1040/14/9/9","qos":"2","datatype":"json","broker":"5438645a.6577cc","nl":false,"rap":true,"rh":0,"x":170,"y":520,"wires":[["dc7e9186723fd52a","c3c14d12c8080ee6","3ad6ce749f939126"]]},{"id":"1128ef7e42860be3","type":"ui_gauge","z":"38061fa379e39e86","name":"Active effect out  L2","group":"b34740c6.f1cb58","order":10,"width":"6","height":"5","gtype":"gage","title":"Active effect out  L2","label":"kW","format":"{{value}}","min":0,"max":"6","colors":["#00b500","#e6e600","#ca3838"],"seg1":"3","seg2":"5","x":570,"y":480,"wires":[]},{"id":"dc7e9186723fd52a","type":"function","z":"38061fa379e39e86","name":"","func":"msg.value =  parseFloat(msg.payload.measurement.value/1000).toFixed(3);\nreturn msg;","outputs":1,"noerr":0,"initialize":"","finalize":"","libs":[],"x":360,"y":480,"wires":[["1128ef7e42860be3"]]},{"id":"b1d492e24341b1eb","type":"mqtt in","z":"38061fa379e39e86","name":"Active effect out  L3","topic":"vscp/25:00:00:00:00:00:00:00:00:00:00:00:08:0D:00:0A/1040/14/10/10","qos":"2","datatype":"json","broker":"5438645a.6577cc","nl":false,"rap":true,"rh":0,"x":170,"y":640,"wires":[["7980eecebf80feba","52b0bca3cdf4d636","59240d1a05ef7918"]]},{"id":"ddb538fd44202e42","type":"ui_gauge","z":"38061fa379e39e86","name":"Active effect out  L3","group":"b34740c6.f1cb58","order":11,"width":"6","height":"5","gtype":"gage","title":"Active effect out  L3","label":"kW","format":"{{value}}","min":0,"max":"6","colors":["#00b500","#e6e600","#ca3838"],"seg1":"3","seg2":"5","x":570,"y":680,"wires":[]},{"id":"7980eecebf80feba","type":"function","z":"38061fa379e39e86","name":"","func":"msg.value =  parseFloat(msg.payload.measurement.value/1000).toFixed(3);\nreturn msg;","outputs":1,"noerr":0,"initialize":"","finalize":"","libs":[],"x":340,"y":680,"wires":[["ddb538fd44202e42"]]},{"id":"06c98721a4cf06f9","type":"comment","z":"38061fa379e39e86","name":"Active effect phases","info":"","x":170,"y":340,"wires":[]},{"id":"ab50bc763ae94086","type":"ui_chart","z":"38061fa379e39e86","name":"Active effect out","group":"b34740c6.f1cb58","order":27,"width":0,"height":0,"label":"Active effect out","chartType":"line","legend":"true","xformat":"HH:mm","interpolate":"linear","nodata":"No data","dot":true,"ymin":"0","ymax":"10","removeOlder":"4","removeOlderPoints":"","removeOlderUnit":"3600","cutout":0,"useOneColor":false,"useUTC":false,"colors":["#2ca02c","#1f77b4","#ec1334","#ff7f0e","#98df8a","#68c9f3","#ff9896","#9467bd","#c5b0d5"],"outputs":1,"useDifferentColor":false,"x":560,"y":580,"wires":[[]]},{"id":"d3e6b0d664bcc542","type":"function","z":"38061fa379e39e86","name":"","func":"msg.payload =  msg.payload.measurement.value/1000;\nmsg.topic = \"Active effect out L1\";\nreturn msg;","outputs":1,"noerr":0,"initialize":"","finalize":"","libs":[],"x":360,"y":440,"wires":[["ab50bc763ae94086"]]},{"id":"c3c14d12c8080ee6","type":"function","z":"38061fa379e39e86","name":"","func":"msg.payload =  msg.payload.measurement.value/1000;\nmsg.topic = \"Active effect out L2\";\nreturn msg;","outputs":1,"noerr":0,"initialize":"","finalize":"","libs":[],"x":360,"y":560,"wires":[["ab50bc763ae94086"]]},{"id":"52b0bca3cdf4d636","type":"function","z":"38061fa379e39e86","name":"","func":"msg.payload =  msg.payload.measurement.value/1000;\nmsg.topic = \"Active effect out L3\";\nreturn msg;","outputs":1,"noerr":0,"initialize":"","finalize":"","libs":[],"x":340,"y":720,"wires":[["ab50bc763ae94086"]]},{"id":"69236a372fd34c50","type":"link in","z":"38061fa379e39e86","name":"Active effect out total","links":["8cf9f8cf50e0f63a"],"x":395,"y":600,"wires":[["ab50bc763ae94086"]]},{"id":"5438645a.6577cc","type":"mqtt-broker","name":"Local","broker":"localhost","port":"1883","clientid":"lynx","usetls":false,"compatmode":false,"protocolVersion":"4","keepalive":"60","cleansession":true,"birthTopic":"","birthQos":"0","birthPayload":"","birthMsg":{},"closeTopic":"","closeQos":"0","closePayload":"","closeMsg":{},"willTopic":"","willQos":"0","willPayload":"","willMsg":{},"sessionExpiry":""},{"id":"b34740c6.f1cb58","type":"ui_group","name":"Power Brattberg house","tab":"c70db629dd6e0ec2","order":1,"disp":true,"width":"18","collapse":false},{"id":"c70db629dd6e0ec2","type":"ui_tab","name":"Power","icon":"dashboard","disabled":false,"hidden":false}]
```

A live demo of data from our office is [here](https://demo.vscp.org/power.html).


## Debug driver

A convenient way to debug the driver is to  setup a virtual serial channel with **socat**

```
socat PTY,link=/dev/ttyS10 PTY,link=/dev/ttyS11
```

now connect the driver to /dev/ttyS10 with some comm parameters and send data on /dev/ttyS11. You can use any baudrate etc as you want.

