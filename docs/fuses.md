# Fuse settings

> ⚠️ **Wrong fuses can lock you out of the chip.**
> Wrong setting of `SPIEN` will disable ISP programming, and lock you out. A wrong `CKSEL` value potentially leaves the chip without a working clock.
> If you just wrote a wrong value and have **not** reset/power-cycled yet, ISP still works: write the correct value immediately.

I recommend using a [fuse calculator](https://www.engbedded.com/fusecalc/) for a better overview and convenient flash command generation.

All values below have SPI programming and brown-out detection (BOD) enabled. I recommend enabling BOD: it prevents flash/EEPROM corruption that happens on rare occasions (see this [report](brownout_memory_corruption.md)). Two thresholds are available; their differences are listed in [Choosing the BOD threshold](#choosing-the-bod-threshold).

The *avrdude arguments* column can be appended directly to an avrdude command line; complete commands are in [Flashing with ISP](flashing_isp.md).

**Go to your board:**

| Board | Section |
|---|---|
| MK-312 with ATmega16A, micro312 | [ATmega16A](#atmega16a--mk-312-micro312-et-312) |
| ET-312 | [ATmega16A on the internal oscillator](#atmega16a-on-the-internal-oscillator-et-312) |
| MK-312 with ATmega32A | [ATmega32A](#atmega32a--mk-312) |
| MK-312 with ATmega1284P | [ATmega1284P](#atmega1284p--mk-312) |

The [BOD threshold comparison](#choosing-the-bod-threshold) follows after the MCU sections.

## ATmega16A — MK-312, micro312, ET-312

External crystal (MK-312, micro312):

| Bootloader | BOD threshold | lfuse | hfuse | avrdude arguments |
|---|---|---|---|---|
| ✅ yes | 4.0 V | `0x3F` | `0xDC` | `-U lfuse:w:0x3f:m -U hfuse:w:0xdc:m` |
| ✅ yes | 2.7 V | `0xBF` | `0xDC` | `-U lfuse:w:0xbf:m -U hfuse:w:0xdc:m` |
| ❌ no | 4.0 V | `0x3F` | `0xDF` | `-U lfuse:w:0x3f:m -U hfuse:w:0xdf:m` |
| ❌ no | 2.7 V | `0xBF` | `0xDF` | `-U lfuse:w:0xbf:m -U hfuse:w:0xdf:m` |

The BOD threshold is selected with the `BODLEVEL` bit (bit 7) of the low fuse; `0xBF` and `0x3F` differ only in that bit. The high fuse does not depend on the threshold.

### ATmega16A on the internal oscillator (ET-312)

The ET-312 has no crystal. Its stock low fuse is `0x24` (internal 8 MHz RC oscillator, BOD at 4.0 V).

| Bootloader | BOD threshold | lfuse | hfuse | avrdude arguments |
|---|---|---|---|---|
| ✅ yes | 4.0 V | `0x24` | `0xDC` | `-U lfuse:w:0x24:m -U hfuse:w:0xdc:m` |
| ✅ yes | 2.7 V | `0xA4` | `0xDC` | `-U lfuse:w:0xa4:m -U hfuse:w:0xdc:m` |

> **ET-312:** there is no need to change any fuse. Keep the stock bootloader and upload the `.upg` ([Updating](updating.md#atmega16a--mk-312-micro312-et-312)). The revENG312 bootloader on the internal oscillator needs a hand-patched calibration byte, and the application alone (no bootloader) is not recommended — see [Internal oscillator and OSCCAL](bootloader.md#internal-oscillator-and-osccal).

## ATmega32A — MK-312

External crystal:

| Bootloader | BOD threshold | lfuse | hfuse | avrdude arguments |
|---|---|---|---|---|
| ✅ yes | 4.0 V | `0x3F` | `0xDA` | `-U lfuse:w:0x3f:m -U hfuse:w:0xda:m` |
| ✅ yes | 2.7 V | `0xBF` | `0xDA` | `-U lfuse:w:0xbf:m -U hfuse:w:0xda:m` |
| ❌ no | 4.0 V | `0x3F` | `0xDF` | `-U lfuse:w:0x3f:m -U hfuse:w:0xdf:m` |
| ❌ no | 2.7 V | `0xBF` | `0xDF` | `-U lfuse:w:0xbf:m -U hfuse:w:0xdf:m` |

The BOD threshold is selected with the `BODLEVEL` bit (bit 7) of the low fuse; `0xBF` and `0x3F` differ only in that bit. The high fuse does not depend on the threshold.

### ATmega32A on the internal oscillator

Use lfuse `0x24` (BOD 4.0 V) or `0xA4` (BOD 2.7 V) instead of the values above; the high fuse stays the same. The bootloader's calibration byte has to match your chip — see [Internal oscillator and OSCCAL](bootloader.md#internal-oscillator-and-osccal).

## ATmega1284P — MK-312

External crystal:

| Bootloader | BOD threshold | lfuse | hfuse | efuse | avrdude arguments |
|---|---|---|---|---|---|
| ✅ yes | 4.3 V | `0xFF` | `0xDC` | `0xFC` | `-U lfuse:w:0xff:m -U hfuse:w:0xdc:m -U efuse:w:0xfc:m` |
| ✅ yes | 2.7 V | `0xFF` | `0xDC` | `0xFD` | `-U lfuse:w:0xff:m -U hfuse:w:0xdc:m -U efuse:w:0xfd:m` |
| ❌ no | 4.3 V | `0xFF` | `0xDF` | `0xFC` | `-U lfuse:w:0xff:m -U hfuse:w:0xdf:m -U efuse:w:0xfc:m` |
| ❌ no | 2.7 V | `0xFF` | `0xDF` | `0xFD` | `-U lfuse:w:0xff:m -U hfuse:w:0xdf:m -U efuse:w:0xfd:m` |

The BOD threshold is selected with the `BODLEVEL` bits of the extended fuse (`efuse`); the low fuse stays the same.

### ATmega1284P on the internal oscillator

Use lfuse `0xE2` (internal 8 MHz RC oscillator) instead of `0xFF`; the high and extended fuses stay the same. The ATmega1284P calibrates its internal oscillator to 8 MHz by itself, no further steps needed.

## Choosing the BOD threshold

Both thresholds protect against the memory corruption described in the [report](brownout_memory_corruption.md). They differ in how far the supply voltage may sag before the MCU is held in reset. The original ET-312 fuse setting uses 4.0 V (lfuse `0x24`).

| | 4.0 V (ATmega16A/32A) / 4.3 V (ATmega1284P) | 2.7 V |
|---|---|---|
| Datasheet range | 3.7–4.5 V / 4.1–4.5 V | 2.5–2.9 V |
| When the 5 V rail sags | The MCU resets as soon as the rail is clearly out of regulation; firmware never runs on a degraded supply | The MCU keeps running down to about 2.7 V, within its 8 MHz specification |
| Rest of the 5 V circuitry | Stops together with the MCU | LCD, supply-referenced ADC readings and output stage control may misbehave between about 4.5 V and 2.7 V while the MCU keeps running |
| Short supply dips (load spikes, weak battery, noisy supply) | Can cause unexpected resets: the worst-case threshold of 4.5 V is only 0.25 V below a 5 V −5 % rail | Tolerated without a reset |
| Voltage margin for EEPROM writes | Larger | Smaller |

The hysteresis is only about 50 mV for all thresholds. To see how much margin your device has for the higher threshold, measure the 5 V rail under load (output running at high levels, battery near empty).
