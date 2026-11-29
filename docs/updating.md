# Updating the firmware via the bootloader

Uploads a `.upg` through the stock or the revENG312 bootloader. No programmer needed. Which bootloader works with which board is listed in [Find your files](../README.md#find-your-files); to install the revENG312 bootloader, see [Flashing with ISP](flashing_isp.md).

> **Note:** Upgrading from the original firmware keeps your settings and user routines. Switching back to the original resets its settings and clears the user routine start vectors. See [EEPROM initialisation](reference_manual/memory_map.md#52-initialisation) for details.

## What you need

- The `.upg` file for your board and MCU (see the sections below).
- A serial connection to the device's 3.5 mm link jack. The link is **RS-232**, so use a USB-to-RS-232 adapter with a cable to the 3.5 mm plug (Tip: RXD, Ring: TXD, Sleeve: GND).
- To know **which bootloader build** is installed (19'200 / 38'400 / 250'000) — the upload tool must use exactly that rate. The stock bootloader uses 19'200.
- An upload tool:

| Tool | 19'200 | 38'400 | 250'000 | Install needed |
|---|---|---|---|---|
| [three-twelve-bee](https://three-twelve-bee.netlify.app/) | ✅ ATmega16A only | ❌ | ❌ | none (browser with Web Serial, e.g. Chrome/Edge) |
| [`tools/fw-utils.py`](../tools/README.md) | ✅ | ✅ | ✅ | Python 3 + `pyserial` (`pip install -r tools/requirements.txt`) |

## 1. Put the device into update mode

Hold down these keys while powering on the device:

| Board | Keys |
|---|---|
| MK-312, micro312 | **MENU** + **RIGHT** |
| ET-312 | **MENU** + **UP** |

Both LEDs blink simultaneously and the device sends `0x43` ("C") every second. The LCD stays **uninitialized** in update mode. See [Entering update mode](bootloader.md#entering-update-mode) if this doesn't happen.

## 2. Upload

Pick the section for your MCU. In the `fw-utils.py` commands, replace `COM3` with your serial port (`COM3` on Windows, `/dev/ttyUSB0` on Linux, `/dev/cu.usbserial-…` on macOS) and `-b 19200` with the baud rate of your **bootloader**. All options are described in [tools/README.md](../tools/README.md).

| Board | Section |
|---|---|
| MK-312 with ATmega16A, micro312, ET-312 | [ATmega16A](#atmega16a--mk-312-micro312-et-312) |
| MK-312 with ATmega32A | [ATmega32A](#atmega32a--mk-312) |
| MK-312 with ATmega1284P | [ATmega1284P](#atmega1284p--mk-312) |

### ATmega16A — MK-312, micro312, ET-312

Works with the stock bootloader and the revENG312 bootloader v1.4.

> **Still on revENG312 bootloader v1.1 or v1.2?** The `.upg` works with it, but updating to v1.4 once via [ISP](flashing_isp.md#atmega16a--mk-312-micro312-et-312) is recommended for its stability improvement. Boxes on the stock bootloader need nothing.

| Board | `.upg` |
|---|---|
| MK-312 | `firmware/mk312/m16a/revENG312_mk312_m16a_1.0.05b.upg` |
| micro312 | `firmware/u312/revENG312_u312_m16a_1.0.05b.upg` |
| ET-312 | `firmware/et312/revENG312_et312_m16a_1.0.05b.upg` |

**With three-twelve-bee** (19'200 baud only):

1. Click the 'Connect' button and select your serial adapter from the web serial list.
2. Click the 'Firmware update' button.
3. Browse to your `.upg` file.
4. Click the 'Write Firmware' button.

**With fw-utils.py** (any baud rate):

```sh
python tools/fw-utils.py -m m16a -u COM3 -b 19200 -i firmware/mk312/m16a/revENG312_mk312_m16a_1.0.05b.upg   # MK-312
python tools/fw-utils.py -m m16a -u COM3 -b 19200 -i firmware/u312/revENG312_u312_m16a_1.0.05b.upg         # micro312
python tools/fw-utils.py -m m16a -u COM3 -b 19200 -i firmware/et312/revENG312_et312_m16a_1.0.05b.upg       # ET-312
```

`-m m16a` is the default and may be left out.

Then continue with [3. After the upload](#3-after-the-upload).

### ATmega32A — MK-312

Needs the **revENG312 bootloader v2.0** — the `.upg` is a trimmed image.

> **Still on bootloader v1.2?** Install v2.0 once via [ISP](flashing_isp.md#atmega32a--mk-312) before uploading v1.0.05b or later.

```sh
python tools/fw-utils.py -m m32a -u COM3 -b 19200 -i firmware/mk312/m32a/revENG312_mk312_m32a_1.0.05b.upg
```

Then continue with [3. After the upload](#3-after-the-upload).

### ATmega1284P — MK-312

Needs the **revENG312 bootloader v2.0** — the `.upg` is a trimmed image.

```sh
python tools/fw-utils.py -m m1284 -u COM3 -b 19200 -i firmware/mk312/m1284/revENG312_mk312_m1284_1.0.05b.upg
```

Then continue with [3. After the upload](#3-after-the-upload).

## 3. After the upload

**Success:** the box reboots and starts the new firmware, and you see the firmware splash screen. With bootloader v2.0, a pause of a few seconds at the end of the upload is normal.

**Failure:** the XMODEM transfer itself is protected block by block (a corrupted block is NAKed and resent). If the bootloader's own checksum verification of the flashed image fails, the device stays in update mode (LEDs blinking, `0x43` "C" sent every second). Upload again.

An interrupted or failed upload is not dangerous: the bootloader itself is never overwritten, so you can simply retry.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| Tool waits forever, nothing happens | Device not in update mode, wrong port, or **baud rate does not match the bootloader build** |
| Transfer starts, then aborts with errors | Cable/adapter problem; at 250'000 baud try a better adapter or use a lower-rate bootloader |
| `fw-utils.py` reports *Input is … too big for the ATmega16(A) image* | `-m` missing or wrong — the error message suggests the right one |
| Upload completes but device stays in update mode | Checksum failed — re-download the `.upg` and compare against `SHA256SUMS` |
| Wrong key symbols on the LCD, or wrong model name on the splash screen | Wrong board variant — pick the `.upg` that matches your box (MK-312, micro312 or ET-312) |
| ATmega32A/1284P upload fails or box stays in update mode | The trimmed `.upg` needs revENG312 bootloader v2.0 — install it via [ISP](flashing_isp.md) |
