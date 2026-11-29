# Changelog

Firmware and bootloader are versioned separately. Firmware versions use the format `major.minor.patch`, with a two-digit patch number (e.g. `1.0.00`). Public beta builds carry a `b` suffix (e.g. `1.0.00b`).

<br>

# revENG312 Firmware
- Full reimplementation of the original's main features, plus additional features and bug fixes listed in the [Reference Manual](docs/reference_manual/README.md#whats-new-or-different-at-a-glance).

## [v1.0.05b] — 2026-11-29

First published release with ATmega1284P support (from v1.0.04b), and first release for the ET-312. Same application as v1.0.04b, except for the faster dial averaging.

### Added
- Firmware for the MK-312 with ATmega1284P (`firmware/mk312/m1284/`). With `fw-utils.py`, the ATmega1284P needs the additional argument `-m m1284`.
- Firmware for the ET-312 (`firmware/et312/`). Same as the MK-312 ATmega16A build, but the LCD shows UP/DOWN arrows instead of LEFT/RIGHT. Recommended: upload the `.upg` through the stock bootloader (see [Bootloader](docs/bootloader.md#internal-oscillator-and-osccal)).

### Changed
- Increased the dial averaging speed: all dials respond faster.
- The ATmega32A and ATmega1284P `.upg` files are now trimmed images, which shortens uploads. They **require revENG312 bootloader v2.0**. The ATmega16A `.upg` files are unchanged and still work with the stock bootloader.

### Tools
- `fw-utils.py` v1.2:
  - `-m` / `--mcu` (`m16a`, `m32a`, `m1284`) replaces `-s` / `--size`. The ATmega32A needs `-m m32a`, the ATmega1284P `-m m1284`.
  - New option `-t` / `--trim` to create trimmed `.upg` images and to restore full images from them. It is not needed to upload the provided `.upg` files.
  - Status output, upload progress and clearer error messages (an input that doesn't fit the selected MCU suggests the right `-m`).
- `xmodem_crc.py`: longer timeout tolerance at the end of the upload.

### Notes for app developers
- The firmware version reported at `0x00FD`–`0x00FF` is now `0x01 0x00 0x05`.

## [v1.0.04b] — 2026-11-17 (not published)

### Added
- Firmware for the MK-312 with ATmega1284P.

### Fixed
- A few minor bugs.

Everything else in this release is internal: code restructuring and internal cleanup. No visible change.

## [v1.0.03b] — 2026-11-16

Maintenance release. The bootloader is unchanged (v1.2).

### Fixed
- A few minor bugs.

### Notes for app developers
- The firmware version reported at `0x00FD`–`0x00FF` is now `0x01 0x00 0x03`.

Everything else in this release is internal: code restructuring and internal cleanup. No visible change.

## [v1.0.02b] — 2026-11-14

ATmega32A support (public beta) and bug fixes.

### Added
- Firmware for the MK-312 with ATmega32A (`firmware/mk312/m32a/`). With `fw-utils.py`, the ATmega32A needs the additional argument `-s 0x7800` (`-m m32a` from `fw-utils.py` v1.2 on).

### Fixed
- After a link timeout, pressing MENU twice didn't completely reload the favourite routine.
- Toggle mode could have wrong timing on some boxes.

### Changed
- The gap between pulses is 40 µs instead of 80 µs.

### Notes for app developers
- The random Multi Adjust value of the Random 1 program moved from `0x4184` to `0x418A`. `0x4184` is no longer used.
- The firmware version reported at `0x00FD`–`0x00FF` is now `0x01 0x00 0x02`.

Everything else in this release is internal: code restructuring, timing and utility refactoring, and exact divisions instead of approximations (frequency, battery scaling). No visible change.

## [v1.0.01b] — 2026-11-11

Bug-fix release. Updating is recommended for all users.

### Fixed
- The start vectors of user routines 7 and 8 weren't cleared correctly, neither on a fresh initialisation nor when upgrading from the original firmware.
- Split mode: channel A could go silent with Audio 3 on one channel.
- Split mode: linked to the slave even when one channel's routine isn't linkable.
- Out-of-range settings sent over serial could be saved under certain conditions, causing Failure 26/28 at every start-up.
- Corrupt settings in EEPROM could leave the box silent or show garbled text. They are now replaced with valid fallback values at start-up.

### Changed
- Smaller code size; no visible change.

### Notes for app developers
- Execute commands `0x06`, `0x0B`, `0x0C` and `0x2B` now ignore values derived from `CURRENT_MENU` that are outside `[LOWEST_MENU, HIGHEST_MENU]`, instead of saving them.
- Execute command `0x07` limits the advanced-parameter index to 0–7. Before, any `CURRENT_MENU` value caused out-of-range reads, and a following `0x0F` could write outside the advanced parameters (`0x800D + index`) and corrupt user module data.
- When loading from EEPROM, top mode and favourite routine are clamped to `0x76`–`0x8F`, split A/B to `0x76`–`0x7E`, power level to 1–3 and baud rate to 0–2.

### Known issue
Boxes set up with v1.0.00b keep the wrong user routine 7/8 start vectors; a factory reset doesn't clear them. To fix this, write `0x55` to EEPROM `0x8001` and restart the box.

## [v1.0.00b] — 2026-11-04

First public beta release.

<br>

# revENG312 Bootloader
- XMODEM-CRC bootloader, compatible with the `.upg` format. v2.0 also accepts trimmed images.
- Three builds per MCU: 19'200, 38'400, 250'000 baud
- Current versions: v1.4 for the ATmega16A, v2.0 for the ATmega32A and ATmega1284P

## [v2.0] — 2026-11-21

ATmega32A and ATmega1284P only. First builds for the ATmega1284P.

- Redesigned to accept trimmed `.upg` images, which shortens uploads. Full-size images are still accepted.
- Includes the stability improvement of v1.4.

## [v1.4] — 2026-11-20

ATmega16A. Updating is recommended for all ATmega16A boxes running the revENG312 bootloader (v1.1 or v1.2). Boxes on the stock bootloader, including the ET-312, need nothing.

- Stability improvement.

## [v1.3] — 2026-11-17 (not published)

- Smaller code size.
- Code cleanup.

## [v1.2] — 2026-11-14

Adds the ATmega32A builds. The code is functionally the same as v1.1, but the image layout changed: the very last byte of the image (flash address `0x3FFF` on the ATmega16A, `0x7FFF` on the ATmega32A) used to be the last character of the copyright signature. It is now `0x9A` and gets loaded into `OSCCAL`. This only matters if the MCU runs on its internal oscillator (see [Internal oscillator and OSCCAL](docs/bootloader.md#internal-oscillator-and-osccal)).

## [v1.1] — 2026-11-04

First public beta release.