# Build the driver from source

The driver is built with CMake 3.16 or later and a C++17 compiler. The first configure downloads the VSCP sources and the header-only libraries the driver uses (nlohmann/json, spdlog, mustache) with FetchContent, so it needs network access. The VSCP commit is pinned in `cmake/vscp-sources.cmake`.

* To build against a local checkout of vscp, add `-DFETCHCONTENT_SOURCE_DIR_VSCP_SOURCES=/path/to/vscp` when you configure.
* To configure again without network access after a first download, add `-DFETCHCONTENT_FULLY_DISCONNECTED=ON`.

## Linux and Raspberry Pi

```bash
sudo apt install build-essential cmake git libexpat1-dev libssl-dev pandoc
git clone https://github.com/grodansparadis/vscpl2drv-energy-p1.git
cd vscpl2drv-energy-p1
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
sudo cmake --install build
```

`pandoc` makes the man page; without it the build skips the man page. `cmake --install` puts the driver in `/var/lib/vscp/drivers/level2/` and the sample configuration and man page under `/usr/share`. Set another prefix with `-DCMAKE_INSTALL_PREFIX=...` when you configure.

Packages (deb, rpm, tar.gz, zip) are made with:

```bash
cd build
cpack
```

The Raspberry Pi packages in the releases are cross built on x86_64 Ubuntu; see `.github/workflows/reusable-build-raspberry-pi.yml` for the steps.

## Windows

You need Visual Studio 2022 with the C++ workload, CMake and [vcpkg](https://vcpkg.io).

```powershell
git clone https://github.com/microsoft/vcpkg.git C:\vcpkg
C:\vcpkg\bootstrap-vcpkg.bat
C:\vcpkg\vcpkg install expat:x64-windows openssl:x64-windows pthreads:x64-windows

git clone https://github.com/grodansparadis/vscpl2drv-energy-p1.git
cd vscpl2drv-energy-p1
cmake -S . -B build -G "Visual Studio 17 2022" -A x64 -DCMAKE_TOOLCHAIN_FILE=C:/vcpkg/scripts/buildsystems/vcpkg.cmake
cmake --build build --config Release
```

The driver is `build\Release\vscpl2drv-energy-p1.dll`. Run `cpack -C Release` in the build folder for the zip, and for an installer if [NSIS](https://nsis.sourceforge.io) is installed.

## macOS

```bash
brew install cmake expat openssl@3 pandoc
git clone https://github.com/grodansparadis/vscpl2drv-energy-p1.git
cd vscpl2drv-energy-p1
cmake --preset macos-release
cmake --build --preset macos-release
```

## The test program

The `test` folder has a program that runs the driver's parser on a captured telegram file instead of a serial port. See [Test and debug](./debug.md).

## Version

Versions are `YY.month.patch`. Each push to `main` raises the patch (or sets it to zero in a new month), and a GitHub Actions workflow commits the new `src/version.h`. `VSCPGetVersion` returns the year, month, patch and a reserved build field, one byte each.

[filename](./bottom-copyright.md ':include')
