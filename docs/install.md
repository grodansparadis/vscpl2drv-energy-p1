# Install the driver

Every [release](https://github.com/grodansparadis/vscpl2drv-energy-p1/releases) has packages for all platforms, a `SHA256SUMS` file with their checksums, and this manual as a PDF.

| Platform | Package |
| --- | --- |
| Debian, Ubuntu (x86_64) | `vscpl2drv-energy-p1_<version>_amd64.deb` |
| Raspberry Pi OS 13 (trixie), 64-bit | `vscpl2drv-energy-p1_<version>_arm64_trixie.deb` |
| Raspberry Pi OS 13 (trixie), 32-bit | `vscpl2drv-energy-p1_<version>_armhf_trixie.deb` |
| Raspberry Pi OS 12 (bookworm), 64-bit | `vscpl2drv-energy-p1_<version>_arm64_bookworm.deb` |
| Raspberry Pi OS 12 (bookworm), 32-bit | `vscpl2drv-energy-p1_<version>_armhf_bookworm.deb` |
| Fedora, RHEL (x86_64) | `vscpl2drv-energy-p1_<version>.rpm` |
| Any Linux (x86_64) | `vscpl2drv-energy-p1_<version>.tar.gz` or `.zip` |
| macOS (Apple silicon) | `vscpl2drv-energy-p1_<version>_macos.dmg`, `.tar.gz` or `.zip` |
| Windows (x64) | `vscpl2drv-energy-p1_<version>_windows.zip` |

`cat /etc/os-release` shows which Raspberry Pi OS release you have (`VERSION_CODENAME`). Take the package for that release: trixie renamed the OpenSSL library package (`libssl3t64`), so a bookworm package stops with "Depends: libssl3 but it is not installable" on trixie.

Check a download against `SHA256SUMS`:

```bash
sha256sum -c --ignore-missing SHA256SUMS      # Linux
shasum -a 256 -c --ignore-missing SHA256SUMS  # macOS
```

## Install with apt

Released packages (`vscpl2drv-energy-p1`) are served by the signed VSCP apt repository
[apt.vscp.org](https://apt.vscp.org), for Debian and Raspberry Pi OS (bullseye, bookworm and trixie) and Ubuntu (jammy and noble).
Add the repository once:

```bash
curl -fsSL https://apt.vscp.org/vscp-archive-keyring.gpg \
  | sudo tee /usr/share/keyrings/vscp-archive-keyring.gpg >/dev/null
. /etc/os-release
echo "deb [signed-by=/usr/share/keyrings/vscp-archive-keyring.gpg] https://apt.vscp.org/ $VERSION_CODENAME main" \
  | sudo tee /etc/apt/sources.list.d/vscp.list
sudo apt update
```

then install with

```bash
sudo apt install vscpl2drv-energy-p1
```

and `sudo apt upgrade` brings new releases. Not every release is built for
every distribution and architecture: if apt does not find the package or the
newest version, take it from the
[releases page](https://github.com/grodansparadis/vscpl2drv-energy-p1/releases). See the
[VSCP apt repository](https://github.com/grodansparadis/vscp/wiki/VSCP-apt-repository) wiki page for more.

## Linux and Raspberry Pi

```bash
sudo apt install ./vscpl2drv-energy-p1_<version>_amd64.deb
```

The package installs:

| File | |
| --- | --- |
| `/var/lib/vscp/drivers/level2/libvscpl2drv-energy-p1.so` | The driver |
| `/usr/share/vscpl2drv-energy-p1/energyp1.json` | A sample configuration, made for the meters of the Swedish grid company Ellevio |
| `/usr/share/man/man1/vscpl2drv-energy-p1.1` | The man page |

Packages before 26.12.7 put the sample configuration and the man page under `/usr/local/share`.

Then:

1. Copy the sample configuration to `/etc/vscp/energyp1.json` and set the serial port in it (see [Configure the driver](./configure.md)).
2. Let the daemon open the serial port. The daemons run as the user `vscp`; add it to the group that owns the port (`dialout` on Debian and Raspberry Pi OS):

   ```bash
   sudo usermod -aG dialout vscp
   ```

3. [Add the driver to the daemon](./daemon.md) and restart the daemon.

## Windows

Unpack the zip. The `bin` folder has `vscpl2drv-energy-p1.dll` and the Microsoft runtime DLLs it needs; keep them together. Point `path-driver` in the daemon's configuration to the DLL, and the serial `port` in the driver's configuration to the meter's COM port, for example `COM3`.

## macOS

Unpack the archive or open the disk image, and point `path-driver` to `libvscpl2drv-energy-p1.dylib`. The serial port is a `/dev/cu.usbserial-...` device.

## The newest build

Each push to `main` builds all packages in GitHub Actions. The newest packages, before they are in a release, can be downloaded from the successful runs (the build badges on the [repository page](https://github.com/grodansparadis/vscpl2drv-energy-p1) link to them), or with the script in the repository:

```bash
scripts/download-artifacts.sh                     # all platforms into ./artifacts
scripts/download-artifacts.sh linux raspberry-pi-arm64
```

The script needs the [GitHub CLI](https://cli.github.com), signed in with `gh auth login`, and checks every package against its checksum. Artifacts are kept for 90 days.

[filename](./bottom-copyright.md ':include')
