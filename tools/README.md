# tools/

| File | Purpose |
|---|---|
| `fw-utils.py` | Upload a `.upg` to a device in update mode (stock or revENG312 bootloader, 19'200 / 38'400 / 250'000 baud); encrypt/decrypt `.upg` files, including trimmed ones |
| `xmodem_crc.py` | XMODEM-CRC sender used by `fw-utils.py` (no external xmodem package needed) |
| `requirements.txt` | Python dependencies |

## Setup

Should work with Python 3.6+ and pyserial 3.x.
Tested with Python 3.14 and pyserial 3.5.

```sh
pip install -r tools/requirements.txt
```

## Usage

All examples are run from the repository root.

```sh
python tools/fw-utils.py -m <mcu> -u <port> -b <baud> -i <file.upg>
```

Exactly one action is required: `-u`, `-e`, `-d` or `-c`.

| Option | Meaning |
|---|---|
| `-u`, `--upload PORT` | **Action:** upload the input `.upg` to the device on this serial port (e.g. `COM3`, `/dev/ttyUSB0`) |
| `-e`, `--encrypt` | **Action:** encrypt the input `.bin` into a `.upg` (needs `-o`). Adds the checksum |
| `-d`, `--decrypt` | **Action:** decrypt the input `.upg` into a `.bin` (needs `-o`) |
| `-c`, `--crc` | **Action:** print the xor/checksum of the input file |
| `-i`, `--input` | Input file (`.upg` for upload/decrypt, `.bin` for encrypt/crc) |
| `-o`, `--output` | Output file for `-e` / `-d` |
| `-m`, `--mcu` | Target MCU, selects the image size: `m16a` (default, ATmega16A, `0x3E00`), `m32a` (ATmega32A, `0x7800`), `m1284` (ATmega1284P, `0x1F800`; `m1284p` is accepted too). **Required for the ATmega32A and ATmega1284P** |
| `-b`, `--baudrate` | Baud rate for upload — must match the installed bootloader build (default: 19200) |
| `-t`, `--trim` | With `-e`: create a trimmed `.upg`. With `-d`: restore the full image from a trimmed `.upg`. Trimmed images need revENG312 bootloader v2.0 (ATmega32A, ATmega1284P). Requires the correct `-m`. Not needed to upload the provided `.upg` files |
| `-v`, `--verbose` | Log every byte exchanged during upload (for troubleshooting) |
| `--version` | Print the tool version |

## Examples

Upload, one line per MCU (replace `COM3` and the baud rate as needed):

```sh
python tools/fw-utils.py -m m16a  -u COM3 -b 19200 -i firmware/mk312/m16a/revENG312_mk312_m16a_1.0.05b.upg
python tools/fw-utils.py -m m32a  -u COM3 -b 19200 -i firmware/mk312/m32a/revENG312_mk312_m32a_1.0.05b.upg
python tools/fw-utils.py -m m1284 -u COM3 -b 19200 -i firmware/mk312/m1284/revENG312_mk312_m1284_1.0.05b.upg
```

The tool prints what it is going to do, waits for the device and shows the progress:

```
revENG312 Firmware utilities v1.2
Uploading .upg
  MCU:         ATmega32(A) (image 0x7800 bytes)
  Input:       firmware/mk312/m32a/revENG312_mk312_m32a_1.0.05b.upg
  Serial port: COM3
  Baudrate:    19200
  Waiting for the box to start the transfer...
  Block 118/118
Upload complete.
```

If the file doesn't fit the selected MCU, the tool says so and suggests the right `-m`.

Decrypt a trimmed `.upg` into the full image, and encrypt it back into a trimmed `.upg` (ATmega32A shown):

```sh
python tools/fw-utils.py -m m32a -d -t -i firmware/mk312/m32a/revENG312_mk312_m32a_1.0.05b.upg -o image.bin
python tools/fw-utils.py -m m32a -e -t -i image.bin -o image.upg
```

## License
These tools are licensed separately from the rest of this repository:
- `fw-utils.py`: BSD-3-Clause, based on code by The Buttshock Project
- `xmodem_crc.py`: 0BSD

Full texts in `LICENSES/`.
