# The revENG312 bootloader

The bootloader is a small program that lives in the boot section at the top of flash. On reset it decides whether to start the application or to wait for a firmware update over the serial port.

## Why use it?

You only need an ISP programmer **once**, to install the bootloader. After that, every update goes through the serial port. Additionally it reduces the risk of mistyped flash commands and checks the flash contents for integrity on every boot.

Compared with the stock bootloader, it flashes faster, doesn't make the LCD backlight flicker and protects itself against uploads of the wrong size (see [Reference Manual 1.2](reference_manual/README.md#12-reveng312-bootloader)).

## Which bootloader for my board?

| Board | MCU | Recommendation |
|---|---|---|
| MK-312, micro312 | ATmega16A | revENG312 bootloader **v1.4**, or keep the stock bootloader — both accept the revENG312 `.upg` |
| ET-312 | ATmega16A | **Keep the stock bootloader.** The revENG312 bootloader works, but needs a hand-patched oscillator calibration byte (see [Internal oscillator](#internal-oscillator-and-osccal)) |
| MK-312 | ATmega32A, ATmega1284P | revENG312 bootloader **v2.0** — required, the `.upg` files are trimmed images |

The full overview of files per board is in [Find your files](../README.md#find-your-files). Installation is described in [Flashing with ISP](flashing_isp.md).

## Entering update mode

Hold down the two keys below while powering on the device:

| Board | Keys |
|---|---|
| MK-312, micro312 | **MENU** + **RIGHT** |
| ET-312 | **MENU** + **UP** |

If both LEDs are blinking simultaneously (and serial advertises `0x43` ("C") every second), the device is in update mode. The LCD stays **uninitialized** in update mode.

If this doesn't happen, either there's no bootloader present, or the high fuse is not programmed correctly (see [fuses](fuses.md)).

## Baud rate builds

The bootloader's baud rate is **fixed at build time**. There is no room in the tiny bootloader (at least on the ATmega16A) for a runtime setting, so every MCU gets three builds:

| Baud rate | Notes |
|---|---|
| 19'200 | **Recommended default.** Works with three-twelve-bee *and* `fw-utils.py`. Matches the stock bootloader's rate. |
| 38'400 | Faster uploads. `fw-utils.py` only. |
| 250'000 | Fastest. `fw-utils.py` only; needs a USB-serial adapter that does 250k cleanly (FTDI, CP2102 and CH340 generally do). |

> If you are unsure, take **19'200**. An update of a ~16 KB image takes well under a minute even at that rate, and it keeps every upload tool available to you.

The files are in `firmware/bootloader/<mcu>/`, named `revENG312_bootloader_<mcu>_<baudrate>_v<version>.hex`. Make sure to pick the folder of your MCU — memory sizes and addresses differ between MCUs.

All three builds of one MCU are otherwise identical: same entry condition, same `.upg` format, same checksum.

## Bootloader baud rate vs. application baud rate

These are **two independent settings**, and they are easy to confuse:

| | Bootloader | Application (revENG312 firmware) |
|---|---|---|
| Used for | Uploading new firmware (`.upg`) | Runtime serial link (remote control, master/slave link, …) |
| Values | 19'200 / 38'400 / 250'000 | 19'200 / 38'400 / 250'000 |
| How it is chosen | Fixed — depends on which `.hex` you flashed | Selectable in the device menu (see [Reference Manual 6.1](reference_manual/README.md#61-baud-rates)) |
| Default | — | 19'200 |
| Changing it | Re-flash a different bootloader `.hex` via ISP | Menu, takes effect immediately |

Changing the baud rate in the device menu does **not** change the rate the bootloader uses, and vice versa. If an upload fails, the first thing to check is that your upload tool uses the rate of the *bootloader* you installed.

## Internal oscillator and OSCCAL

*Only relevant if the MCU runs on its internal RC oscillator instead of an external crystal — this is the case on the ET-312. MK-312 and micro312 boards with a crystal can skip this section.*

On every boot, the revENG312 bootloader loads the very last byte of its image into the `OSCCAL` register, which trims the internal oscillator:

| MCU | Address in flash | Default |
|---|---|---|
| ATmega16A | `0x3FFF` (last byte of the bootloader image) | `0x9A` |
| ATmega32A | `0x7FFF` (last byte of the bootloader image) | `0x9A` |
| ATmega1284P | — | not needed: the ATmega1284P calibrates its internal oscillator to 8 MHz by itself |

The default value is a typical value, not the one of your chip. Every ATmega16A/32A has its own 8 MHz calibration value, stored in the signature row by the factory. If the value is off, the oscillator runs too fast or too slow, which can break serial communication (uploads and the serial link) and the initialisation timing of the LCD and the output stage.

To use the revENG312 bootloader on the internal oscillator, read your chip's 8 MHz calibration byte from the signature row and write it into the last byte of the bootloader `.hex` before flashing it (the Intel HEX record checksum has to be updated as well). This is intended for users who know how to do that; no further instructions are given here.

**ET-312: keep the stock bootloader** and just upload the `.upg` (see [Updating](updating.md#atmega16a--mk-312-micro312-et-312)). This avoids the calibration problem completely.

Without any bootloader (application flashed as `.bin`), nothing loads the 8 MHz calibration value, so running the application alone on the internal oscillator is not recommended.

Fuse values for the internal oscillator are listed per MCU in [fuses.md](fuses.md).
