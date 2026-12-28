# Changes in vscpl2drv-energy-p1

Every change that goes into a release is listed here, newest release first.
Add each change under **Unreleased** when it is made. When a release is
tagged, rename **Unreleased** to the version and date, and start a new
**Unreleased** section above it.

## Unreleased

- Docs: link to the documentation at the top of the README
- vscp library b77097bc: VSCP event dates read from JSON and XML were one month late, and the legacy JSON key `vscpObId` is read
## v26.12.14 - 2026-12-23

- Docs: install with apt from the VSCP apt repository, https://apt.vscp.org
- Fix: a log file that cannot be opened no longer stops the driver: it is reported, and the driver logs without it. The log file is only opened when file logging is enabled.

## v26.12.11 - 2026-12-17

- Raspberry Pi packages for both Debian releases: `_bookworm` and `_trixie` (Raspberry Pi OS 13). The armhf package did not install on trixie ("Depends: libssl3 but it is not installable"): trixie renamed OpenSSL's package libssl3t64, and on 32-bit ARM it is not compatible with libssl3. The cross build names the package the build system has

## v26.12.9 - 2026-12-17

- CLASS2.MEASUREMENT_FLOAT (1060) events are sent; a test was the wrong way round, so they were only sent when building them failed
- CLASS1.MEASUREMENT (10) events are sent (they were built but never queued), with the unit and sensor index in the right places; new item setting "coding" ("string" or "float"). An item with another class is refused with an error when the configuration is read
- The value and unit are read from the last "(...)" of a line, not from a fixed position, so lines with a time stamp before the value (the gas meter's 0-1:24.2.1) work. A line without a number is logged and skipped instead of throwing in the worker thread
- A unit that is not in "units" is sent as unit 0 with a warning (once per item); it was sent as -1 (255)
- Alarms: the comparison was the wrong way round; all of >, <, >=, <=, == and != work (only > and < were read, and an unknown operator now drops the alarm with an error); an off alarm is no longer dropped when its variable has an on alarm, and the two work as a pair (Alarm occurred while the on condition holds, or once with one-shot; Alarm reset once when the off condition is reached); an off alarm always sends Alarm reset; one-shot alarms are armed again; the alarm fields are initialised (an alarm could be sent at once from uninitialised memory)
- Man page rewritten to match the driver
- Manual in docsify format (docs/), on GitHub Pages: https://grodansparadis.github.io/vscpl2drv-energy-p1. Checked against the code, with the known problems (class 1060 and Level I events are not sent, alarm comparisons) documented. The README is shortened to point to it
- The PDF manual is attached to every release (vscpl2drv-energy-p1-<tag>.pdf) and kept as vscpl2drv-energy-p1.pdf on the docs-latest release (workflow docs-pdf.yml)
- Linux packages: the sample configuration and man page are in /usr/share (they were in /usr/local/share)
- Sample configuration: "izone" is "zone", and the first of two "alarms" lists (which the driver never read) is removed

## v26.12.5 - 2026-12-17

- Build against vscp master dedd2a08b (was 6161b4765): Comm::isOpen() fix, serial port opened with O_NOCTTY, newer class and type definitions, the MQTT client flag fix

## v26.12.1 - 2026-12-01

- Build against vscp v26.12.1.3 (was d75d4f5c6)
- The Linux packages are built on Ubuntu 22.04, so they install and load on Debian 12 and Ubuntu 22.04/24.04 (built on ubuntu-latest the driver needed glibc 2.42), and the .deb depends on the runtime libraries the driver needs (it depended on libexpat-dev and libssl-dev)
- The same driver works in vscp-tcpip-daemon and vscp-mqtt-daemon. The library exports only the driver API and keeps its spdlog, fmt, json and VSCP helper code private. Before, it shared these with vscp-mqtt-daemon, and its logger setup stopped that daemon ("logger with name 'logger' already exists")
- More than one instance of the driver can run in one daemon. The logging is set up once per process and shut down with the last instance, before the daemon unloads the library
- No exception leaves the driver API; an error in VSCPOpen is reported as a failed open
- The README and man page show the driver configuration for both daemons (JSON) instead of the old vscpd.conf XML
- test/daemons/test_daemons.py runs the driver in both daemons and checks the events they deliver
- Build against the latest vscp master (d75d4f5c6)
- Man page vscpl2drv-energy-p1(1) describes the driver and its configuration file. It is converted from man/vscpl2drv-energy-p1.1.md with pandoc when the driver is built and installed in share/man/man1; old man page scripts and generated files are removed
- Make scripts/download-artifacts.sh generic: every workflow, artifact name filters, and checksum files that cover other artifacts
- Add scripts/download-artifacts.sh to download and verify the latest CI packages
- Add a SHA256SUMS file with package checksums to every CI build artifact
- Split CI into one workflow per platform (Linux, macOS, Windows, Raspberry Pi arm64 and armhf), each with a build badge in the README
- Add license and build badges to the README (d8dce68)
- Replace third_party submodules with FetchContent (77db80b)
- Open the serial port directly in the Linux SerialPort wrapper (e0e9981)
- Recover from serial port failures instead of hanging (c0e5cdf)
- Removed CPACK_DEBIAN_PACKAGE_ARCHITECTURE setting (880bf6d)
- Fixed make issue for CI  Raspberry Pi ARM64 and ARMHF (54152bc)
- Added CI for Raspberry Pi ARM64 and ARMHF (de2bf26)
- Fixed Windows CI missing NSIS install (cd8c10b)
- Fixed Windows CI linker problem (55bdd81)
- Uppdated CI (8046795)
- Added CI for Windows (26456ce)
- Added CI (d918256)
- Logo from github (1d8d38e)
- Changed path to logo (d8b6801)
- Updated submodules to latest (f532655)
- Updated version (79322a5)
- Fixed formatting (1d537ca)
- Added web demo folder (64115b2)
- Added test (7a5e715)
- Updated copyright year (db9c297)
- Tidy up (2b831df)
- referenced newer version of my submodule (4b901ed)
- Corrected updated paths (843945b)
- Removed environment specified path to VSCP folder (2ae9bfe)
- Updated driver code to compile/work with latest project code (9e9a5bd)
- Version noow ectracted from version.h (8608f69)
- Fixed sometimes needed ref to inttypes (81f2e60)
- Fixed log error (40a85f1)
- spdlog now uses header only (8ab2611)
- Removed unused code (96c0393)
- Added flags for pic compile/linking (77a7eda)
- All third part modules are now used as submodules (41849b6)
- fastpbkdf2 added as submodule (f59489a)
- Added mustache as submodule (d42dc85)
- spdlog now static precompiled (ad19ae6)
- Added domment (6a69d0c)
- Updated version (ff4c81c)
- Added precompiled spdlog (01e4fe2)
- Chenged default logging on cosole to trace (5578104)
- Install googletest from marketplace (5f322c2)
- C (11429b8)
- Added submodules checkout to CI (0a97934)
- Fixed syntax error (cb9f683)
- Added curl to script (cd4547b)
- Fixed action script (24a0bb6)
- Fixed oath to spdlog include (70d2645)
- Fixed path to spdloh and json (c5f5002)
- Added spdlog as a submodule (b1c504a)
- Changed log defaults (off) (02cc512)
- Updated copyright (bb3a311)
- Cleaned up (ad8a389)
- ...and 2 earlier commits (see `git log`)

## v15.0.0 - 2021-10-05

- Added CHANGELOG (c1bcc26)
- docs: Updated readme witrh info about driver configuration file (5c51039)
- fix: more ci workflow fixes (a44e37c)
- fix: ci fixed to work with latest spdlog (bc9d51b)
- fix: Sample file had wrong unit caps. (3ca2ea6)
- docs: Spelling (a359740)
- Fixed config file. Was using energy events fro effect. (7e1a9f1)
- Fixed locale (bcaec61)
- Moved debug logs to "trace" (cebc009)
- Format (bda1e61)
- Now checking out vscp base repo. (f77d7c9)
- Refactored work loop (83b0b27)
- Formatted (4e4a4c0)
- Simplified serial port read loop (d48c965)
- Fixed alarm events (706f587)
- Nickname not set in low byte of GUID (1f8e4c5)
- Moved event initialization closer to send (bc79a6d)
- Fixed problem with GUID assignement (c669cd1)
- Debug (30e13c5)
- Added GUID debug (e63a967)
- Format (c55703f)
- Format (9ccfa4a)
- Fixed GUID save (7db1813)
- VSCP type fixed (dcdcf97)
- Fixed debug messages (e1b7ef5)
- Removed spacec in tokens (17d1c69)
- Fixed parsing (ed25ad1)
- Adding items now - not just parse (fce4a62)
- Format (adef698)
- Changed parse logic (d1a857c)
- Line read changed (e58ae46)
- Changed line read logic (9452d66)
- Added even mopre debug msg (995ea55)
- Added debuig messags in workloop (9e2cb52)
- Fixed format characters for log (dae9793)
- Fixed exception when reading units of config (9c2e742)
- Removed double init of log (3556067)
- Added more debug printouts (54e8c9d)
- Fixed token (117c211)
- Fixed config token (0963f37)
- Fixed keyfile load error (a3ddf14)
- Changed default log level (e04287d)
- Added debug printouts to read config (cfa90ed)
- Fixe dlog path (8ff15dc)
- Fixed log error (69c595b)
- Added console log config (5ecc1c2)
- Set defaults (9754800)
- Getting started for tests (10d8289)
- Validated config read in (3b2d25f)
- Fixed eventloop (1b39db9)
- ...and 6 earlier commits (see `git log`)
