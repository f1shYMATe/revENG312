# Firmware files

Which files belong to which board is listed in [Find your files](../README.md#find-your-files).

## File types

| File | Contents | Flash with |
|---|---|---|
| `.upg` | Encrypted application image with checksum | Bootloader — see [Updating](../docs/updating.md) |
| `.bin` | Raw application image, unencrypted | ISP programmer, no bootloader — see [Flashing with ISP](../docs/flashing_isp.md) |
| `.hex` | Bootloader (Intel HEX, carries its own load address) | ISP programmer — see [Flashing with ISP](../docs/flashing_isp.md) |
| `SHA256SUMS` | Checksums of all release files | see [Verifying downloads](#verifying-downloads) |

The ATmega32A and ATmega1284P `.upg` files are **trimmed**: they only contain the used part of the application area plus its top page, which makes uploads shorter. They need the revENG312 bootloader v2.0.

## File names

```
<target>/<mcu>/revENG312_<target>_<mcu>_<version>.upg       (.bin)
bootloader/<mcu>/revENG312_bootloader_<mcu>_<baudrate>_v<version>.hex
```

| Placeholder | Values |
|---|---|
| `<target>` | `mk312` (MK-312), `u312` (micro312), `et312` (ET-312) |
| `<mcu>` | `m16a` (ATmega16A), `m32a` (ATmega32A), `m1284` (ATmega1284P) — `u312/` and `et312/` have no MCU subfolder |
| `<baudrate>` | `19200`, `38400`, `250k` |
| `<version>` | e.g. `1.0.05b` — `b` = public beta |

Examples: `mk312/m16a/revENG312_mk312_m16a_1.0.05b.upg`, `et312/revENG312_et312_m16a_1.0.05b.upg`, `bootloader/m16a/revENG312_bootloader_m16a_19200_v1.4.hex`

## Per MCU

| MCU | Bootloader | Bootloader start address | `fw-utils.py` |
|---|---|---|---|
| ATmega16A | v1.4, or stock | `0x3E00` | `-m m16a` (default) |
| ATmega32A | v2.0 | `0x7800` | `-m m32a` |
| ATmega1284P | v2.0 | `0x1F800` | `-m m1284` |

The application area is the flash below the bootloader start address.

## Verifying downloads

```sh
sha256sum -c SHA256SUMS                                                 # Linux / macOS
certutil -hashfile mk312\m16a\revENG312_mk312_m16a_1.0.05b.upg SHA256   # Windows, compare by hand
```

## Versions

| Firmware | Bootloader | Date | Notes |
|---|---|---|---|
| v1.0.05b | v1.4 (m16a) / v2.0 (m32a, m1284) | 2026-11-29 | ATmega1284P and ET-312 support, trimmed images for ATmega32A/1284P, faster dial averaging |
| v1.0.03b | v1.2 | 2026-11-16 | Internal restructuring, minor bug fixes |
| v1.0.02b | v1.2 | 2026-11-14 | ATmega32A support, bug fixes |
| v1.0.01b | v1.1 | 2026-11-11 | Bug-fix release |
| v1.0.00b | v1.1 | 2026-11-04 | First public beta release |

Older versions are available from the [Releases](../../../releases) page.
