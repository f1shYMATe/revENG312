# Flashing with an ISP programmer

You need an ISP programmer (USBasp, Arduino-as-ISP, AVRISP mkII, Atmel-ICE, …), [avrdude](https://github.com/avrdudes/avrdude), and access to the ISP header on the board. All commands are run from the repository root.

In all commands below, replace `-c usbasp` with your programmer (`-c stk500v1 -P COMx -b 19200` for Arduino-as-ISP, `-c atmelice_isp`, …).

There are two ways to go:

- **A) Install the bootloader** — *recommended.* One ISP session; all later updates go over the serial port ([Updating](updating.md)).
- **B) Application only** — for people who always have a programmer at hand and want no bootloader.

> **Note:** ISP programming always erases the whole flash (and the EEPROM unless the `EESAVE` fuse is programmed) — that is how the AVR serial programming protocol works. After installing the bootloader, the application is gone, regardless of programmer. This is why the application is installed *afterwards*, through the bootloader.

## Before you start

1. You could **back up the original firmware**, but only if the chip is not read-protected. If you didn't build the device yourself, chances are high that this won't work. If it is locked, the read returns garbage — that's expected.
   ```sh
   avrdude -c usbasp -p m16a -U flash:r:original_flash.bin:r -U eeprom:r:original_eeprom.bin:r
   ```
   (`-p m32a` for the ATmega32A, `-p m1284p` for the ATmega1284P.)
2. **Note the current fuses:**
   ```sh
   avrdude -c usbasp -p m16a   -U lfuse:r:-:h -U hfuse:r:-:h                  # ATmega16A
   avrdude -c usbasp -p m32a   -U lfuse:r:-:h -U hfuse:r:-:h                  # ATmega32A
   avrdude -c usbasp -p m1284p -U lfuse:r:-:h -U hfuse:r:-:h -U efuse:r:-:h   # ATmega1284P
   ```
3. **Pick a bootloader baud rate** (A only) — see [Baud rate builds](bootloader.md#baud-rate-builds). The commands below use 19'200; replace `19200` in the file name with `38400` or `250k` for the other builds.

**Then go to your board:**

| Board | Section |
|---|---|
| MK-312 with ATmega16A, micro312 | [ATmega16A](#atmega16a--mk-312-micro312-et-312) |
| ET-312 | [ET-312 / internal oscillator](#et-312--internal-oscillator) |
| MK-312 with ATmega32A | [ATmega32A](#atmega32a--mk-312) |
| MK-312 with ATmega1284P | [ATmega1284P](#atmega1284p--mk-312) |

Read the [Notes](#notes) at the end as well.

## ATmega16A — MK-312, micro312, ET-312

> **ET-312:** don't use ISP at all — keep the stock bootloader and [upload the `.upg`](updating.md#atmega16a--mk-312-micro312-et-312). See [ET-312 / internal oscillator](#et-312--internal-oscillator) below.

### A) Install the bootloader

1. Set the fuses for *bootloader: yes* from the [ATmega16A fuse table](fuses.md#atmega16a--mk-312-micro312-et-312) (one line, depending on the [BOD threshold](fuses.md#choosing-the-bod-threshold)):
   ```sh
   avrdude -c usbasp -p m16a -U lfuse:w:0x3f:m -U hfuse:w:0xdc:m   # BOD 4.0 V
   avrdude -c usbasp -p m16a -U lfuse:w:0xbf:m -U hfuse:w:0xdc:m   # BOD 2.7 V
   ```
2. Erase the chip & flash the bootloader:
   ```sh
   avrdude -c usbasp -p m16a -e -U flash:w:firmware/bootloader/m16a/revENG312_bootloader_m16a_19200_v1.4.hex:i
   ```
3. Disconnect the programmer and [upload the `.upg`](updating.md#atmega16a--mk-312-micro312-et-312).

### B) Application only

1. Set the fuses for *bootloader: no* from the [ATmega16A fuse table](fuses.md#atmega16a--mk-312-micro312-et-312) (one line, depending on the [BOD threshold](fuses.md#choosing-the-bod-threshold)):
   ```sh
   avrdude -c usbasp -p m16a -U lfuse:w:0x3f:m -U hfuse:w:0xdf:m   # BOD 4.0 V
   avrdude -c usbasp -p m16a -U lfuse:w:0xbf:m -U hfuse:w:0xdf:m   # BOD 2.7 V
   ```
2. Erase the chip & flash the `.bin` for your board:
   ```sh
   avrdude -c usbasp -p m16a -e -U flash:w:firmware/mk312/m16a/revENG312_mk312_m16a_1.0.05b.bin:r   # MK-312
   avrdude -c usbasp -p m16a -e -U flash:w:firmware/u312/revENG312_u312_m16a_1.0.05b.bin:r         # micro312
   ```

### ET-312 / internal oscillator

The ET-312 runs on the internal RC oscillator. Recommended: **don't flash anything via ISP**, keep the stock bootloader and [upload the `.upg`](updating.md#atmega16a--mk-312-micro312-et-312).

If you install the revENG312 bootloader anyway, follow A) with the [internal oscillator fuses](fuses.md#atmega16a-on-the-internal-oscillator-et-312), and patch your chip's calibration byte into the bootloader `.hex` first — see [Internal oscillator and OSCCAL](bootloader.md#internal-oscillator-and-osccal). Flashing the application alone (B) is not recommended on the internal oscillator, since nothing loads the calibration value.

## ATmega32A — MK-312

### A) Install the bootloader

1. Set the fuses for *bootloader: yes* from the [ATmega32A fuse table](fuses.md#atmega32a--mk-312) (one line, depending on the [BOD threshold](fuses.md#choosing-the-bod-threshold)):
   ```sh
   avrdude -c usbasp -p m32a -U lfuse:w:0x3f:m -U hfuse:w:0xda:m   # BOD 4.0 V
   avrdude -c usbasp -p m32a -U lfuse:w:0xbf:m -U hfuse:w:0xda:m   # BOD 2.7 V
   ```
2. Erase the chip & flash the bootloader:
   ```sh
   avrdude -c usbasp -p m32a -e -U flash:w:firmware/bootloader/m32a/revENG312_bootloader_m32a_19200_v2.0.hex:i
   ```
3. Disconnect the programmer and [upload the `.upg`](updating.md#atmega32a--mk-312).

### B) Application only

1. Set the fuses for *bootloader: no* from the [ATmega32A fuse table](fuses.md#atmega32a--mk-312) (one line, depending on the [BOD threshold](fuses.md#choosing-the-bod-threshold)):
   ```sh
   avrdude -c usbasp -p m32a -U lfuse:w:0x3f:m -U hfuse:w:0xdf:m   # BOD 4.0 V
   avrdude -c usbasp -p m32a -U lfuse:w:0xbf:m -U hfuse:w:0xdf:m   # BOD 2.7 V
   ```
2. Erase the chip & flash the `.bin`:
   ```sh
   avrdude -c usbasp -p m32a -e -U flash:w:firmware/mk312/m32a/revENG312_mk312_m32a_1.0.05b.bin:r
   ```

### ATmega32A on the internal oscillator

Use the [internal oscillator fuses](fuses.md#atmega32a-on-the-internal-oscillator) and patch your chip's calibration byte into the bootloader `.hex` before step A2 — see [Internal oscillator and OSCCAL](bootloader.md#internal-oscillator-and-osccal). Application only (B) is not recommended on the internal oscillator.

## ATmega1284P — MK-312

### A) Install the bootloader

1. Set the fuses for *bootloader: yes* from the [ATmega1284P fuse table](fuses.md#atmega1284p--mk-312) (one line, depending on the [BOD threshold](fuses.md#choosing-the-bod-threshold)):
   ```sh
   avrdude -c usbasp -p m1284p -U lfuse:w:0xff:m -U hfuse:w:0xdc:m -U efuse:w:0xfc:m   # BOD 4.3 V
   avrdude -c usbasp -p m1284p -U lfuse:w:0xff:m -U hfuse:w:0xdc:m -U efuse:w:0xfd:m   # BOD 2.7 V
   ```
2. Erase the chip & flash the bootloader:
   ```sh
   avrdude -c usbasp -p m1284p -e -U flash:w:firmware/bootloader/m1284/revENG312_bootloader_m1284_19200_v2.0.hex:i
   ```
3. Disconnect the programmer and [upload the `.upg`](updating.md#atmega1284p--mk-312).

### B) Application only

1. Set the fuses for *bootloader: no* from the [ATmega1284P fuse table](fuses.md#atmega1284p--mk-312) (one line, depending on the [BOD threshold](fuses.md#choosing-the-bod-threshold)):
   ```sh
   avrdude -c usbasp -p m1284p -U lfuse:w:0xff:m -U hfuse:w:0xdf:m -U efuse:w:0xfc:m   # BOD 4.3 V
   avrdude -c usbasp -p m1284p -U lfuse:w:0xff:m -U hfuse:w:0xdf:m -U efuse:w:0xfd:m   # BOD 2.7 V
   ```
2. Erase the chip & flash the `.bin`:
   ```sh
   avrdude -c usbasp -p m1284p -e -U flash:w:firmware/mk312/m1284/revENG312_mk312_m1284_1.0.05b.bin:r
   ```

### ATmega1284P on the internal oscillator

Only the low fuse changes — see [ATmega1284P on the internal oscillator](fuses.md#atmega1284p-on-the-internal-oscillator). The ATmega1284P calibrates itself to 8 MHz, so A) and B) work without further steps.

## Notes

- The bootloader `.hex` carries its own load address (`0x3E00` on the ATmega16A, `0x7800` on the ATmega32A, `0x1F800` on the ATmega1284P), so it lands in the boot section. Always use the `.hex` — never convert it to `.bin`.
- **Expected result after A):** the flash contains only the bootloader. With no valid application present, the device stays in update mode after power-on (both LEDs blinking simultaneously).
