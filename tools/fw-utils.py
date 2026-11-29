#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) 2016, The Buttshock Project
# Copyright (c) 2026, fishYMATe (modifications)
# Full license text: LICENSES/BSD-3-Clause.txt
#
# Based on scripts/fw-utils.py from
# https://github.com/teledildonics/buttshock-et312-firmware
#
# Versions:
#   1.0  original Buttshock script
#   1.1  custom xmodem_crc uploader, configurable image size/baud rate,
#        removed firmware downloader
#   1.2  --trim for trimmed .upg files (bootloader v2.0+), -m/--mcu selects the
#        image size (replaces -s/--size), status output and upload progress

import argparse
import copy
import logging
import sys

VERSION = "1.2"
TITLE = "revENG312 Firmware utilities v" + VERSION

# Supported MCUs: name: (display name, application image size in bytes)
# One name per MCU family, the variants have the same image size.
MCUS = {
    "m16a":  ("ATmega16(A)",   0x3e00),
    "m32a":  ("ATmega32(A)",   0x7800),
    "m1284": ("ATmega1284(P)", 0x1f800),
}

# Further accepted -m names (not listed in the help): alias: name in MCUS
MCU_ALIASES = {
    "m1284p": "m1284",
}


def info(key, value):
    """Print one aligned "key: value" status line."""
    print("  %-12s %s" % (key + ":", value))


def error(msg):
    """Print a message to stderr, after the status output printed so far."""
    sys.stdout.flush()
    print(msg, file=sys.stderr)
    sys.stderr.flush()


class ImageTooBig(ValueError):
    """The input does not fit the image size of the selected MCU."""

    def __init__(self, length, size):
        ValueError.__init__(self, "Input is %d bytes, larger than image size %d" % (length, size))
        self.length = length
        self.size = size


class ET312FirmwareUtils(object):

    KEYS = [0x65, 0xed, 0x83]
    IV = [0xb9, 0xfe, 0x8f]

    PAGE_SIZE = 256     # --trim: flash page size, the top page holds the trailer

    def __init__(self, input_file, output_file=None, size=MCUS["m16a"][1], pad=True):
        self.size = size
        self.iv = copy.copy(ET312FirmwareUtils.IV)
        with open(input_file, "rb") as f:
            self.input_file = bytearray(f.read())
        if pad:
            # Only plaintext (encrypt / crc) is padded. Padding ciphertext (.upg for
            # upload / decrypt) would only append garbage.
            self.fill_space()
        elif len(self.input_file) > self.size:
            raise ImageTooBig(len(self.input_file), self.size)
        self.output_file = open(output_file, "wb") if output_file else None

    def close(self):
        if self.output_file:
            self.output_file.close()

    def generate_crc(self):
        xor = 0
        add = 0
        for c in range(self.size - 16):
            xor ^= self.input_file[c]
            add += self.input_file[c]
        return [xor, (add & 0xff), ((add >> 8) & 0xff)]

    def trim(self, data):
        """
        "The last page goes to the top": return the image pages (trailing 0xFF
        stripped, rounded up to a full page) followed by the top page of the
        region, which holds the trailer. The bootloader writes the last page it
        receives to the top page and erases the gap in between to 0xFF.
        If the image reaches the top page, the full region is returned.
        """
        page = self.PAGE_SIZE
        if self.size % page:
            raise ValueError("Image size 0x%x is not a multiple of the page size %d"
                             % (self.size, page))
        top = self.size - page
        end = len(bytes(data[:top]).rstrip(b'\xff'))
        end = (end + page - 1) // page * page
        if end >= top:
            stream = data
        else:
            stream = data[:end] + data[top:]
        info("Trimmed", "image 0x%x bytes + top page => %d bytes, %d blocks"
             % (min(end, top), len(stream), len(stream) // 128))
        return stream

    def untrim(self, stream):
        """
        Inverse of trim(), the same placement the bootloader does: all pages but
        the last one go to address 0.., the last page goes to the top page of the
        region, everything in between is 0xFF. A full-size stream is returned as is.
        """
        page = self.PAGE_SIZE
        if self.size % page:
            raise ValueError("Image size 0x%x is not a multiple of the page size %d"
                             % (self.size, page))
        if not stream or len(stream) % page:
            raise ValueError("Trimmed input is %d bytes, not a whole number of %d byte pages"
                             % (len(stream), page))
        if len(stream) == self.size:
            return stream
        top = self.size - page
        region = bytearray(b'\xff' * self.size)
        region[:len(stream) - page] = stream[:-page]
        region[top:] = stream[-page:]
        info("Untrimmed", "image 0x%x bytes + top page => region 0x%x bytes"
             % (len(stream) - page, self.size))
        return region

    def encrypt(self, write_crc=True, trim=False):
        funcs = {0: lambda x: ((x - 0x41 if x >= 0x41
                                else ((x - 0x41) + 0x100)) ^ 0x62) & 0xff,
                 1: lambda x: (x >> 4) | ((x & 0x0f) << 4),
                 2: lambda x: x}

        if write_crc:
            crc = self.generate_crc()
            for i in range(3):
                self.input_file[-16 + i] = crc[i]

        data = self.trim(self.input_file) if trim else self.input_file

        for i in range(0, len(data)):
            n = data[i]
            choice = i % 3
            output = funcs[choice](n ^ self.iv[choice] ^ self.KEYS[choice])
            self.output_file.write(bytearray([output]))
            self.iv[choice] = output

    def decrypt(self, untrim=False):
        funcs = {0: lambda x: ((x ^ 0x62) + 0x41) & 0xff,
                 1: lambda x: (x >> 4) | ((x & 0x0f) << 4),
                 2: lambda x: x}

        data = bytearray()
        for i in range(0, len(self.input_file)):
            n = self.input_file[i]
            choice = i % 3
            data.append(funcs[choice](n) ^ self.iv[choice] ^ self.KEYS[choice])
            self.iv[choice] = n

        if untrim:
            data = self.untrim(data)
        elif len(data) < self.size:
            error("WARNING: Input is %d bytes, shorter than the image size %d. "
                  "If it is a trimmed .upg, use --trim to rebuild the full image; "
                  "writing the raw stream." % (len(data), self.size))
        self.output_file.write(data)

    def fill_space(self):
        if len(self.input_file) > self.size:
            raise ImageTooBig(len(self.input_file), self.size)
        self.input_file += bytearray([0] * (self.size - len(self.input_file)))

    def upload(self, port, baudrate=19200, progress=None):
        import serial
        from xmodem_crc import XmodemCRC
        import io

        s = serial.Serial(port, baudrate, timeout=1,
                          parity=serial.PARITY_NONE,
                          bytesize=8, stopbits=1,
                          xonxoff=0, rtscts=0)
        print("  Waiting for the box to start the transfer...", flush=True)

        def getc(size, timeout=1):
            return s.read(size)

        def putc(data, timeout=1):
            return s.write(data)

        modem = XmodemCRC(getc, putc, progress)
        try:
            return modem.send(io.BytesIO(self.input_file))
        finally:
            s.close()


class Progress(object):
    """Upload progress on one console line. Log messages start on a fresh line."""

    def __init__(self):
        self.open = False

    def __call__(self, block, total):
        print("\r  Block %d/%d" % (block, total), end="", flush=True)
        self.open = True

    def end_line(self):
        if self.open:
            print(flush=True)
            self.open = False


class ProgressLogHandler(logging.StreamHandler):
    """Log handler that ends an open progress line first."""

    def __init__(self, progress):
        logging.StreamHandler.__init__(self)
        self.progress = progress

    def emit(self, record):
        self.progress.end_line()
        logging.StreamHandler.emit(self, record)


def too_big_message(err, mcu, making_image):
    """Error text for an input that does not fit the selected MCU, with the MCUs it fits."""
    name = MCUS[mcu][0]
    msg = "ERROR: Input is %d bytes, too big for the %s image (0x%x bytes)." % (err.length, name, err.size)
    fits = [m for m, (_, size) in MCUS.items() if size >= err.length]
    if not fits:
        return msg[:-1] + ", and too big for any supported MCU."
    opts = " or ".join("-m " + m for m in fits)
    these = "these MCUs" if len(fits) > 1 else "this MCU"
    if making_image:
        return msg + "\n       Use %s to make an image for %s." % (opts, these)
    return msg + "\n       Use %s if the file is for %s." % (opts, these)


def main():
    mcu_help = ", ".join("%s = %s (0x%x bytes)" % (m, n, s) for m, (n, s) in MCUS.items())
    parser = argparse.ArgumentParser(description=TITLE)
    parser.add_argument("--version", action="version", version=TITLE)
    parser.add_argument("-i", "--input", dest="input_file",
                        help="File to take action on")
    parser.add_argument("-o", "--output", dest="output_file",
                        help="File to output, if needed by action")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("-d", "--decrypt", dest="decrypt", action="store_true",
                        help="Decrypt input file, store in output file")
    action.add_argument("-e", "--encrypt", dest="encrypt", action="store_true",
                        help="Encrypt input file, store in output file."
                        " Adds checksum to output by default.")
    action.add_argument("-u", "--upload", dest="upload", metavar="PORT",
                        help="Upload input file to box, expects com port as " +
                        "argument. (requires the pyserial package)")
    action.add_argument("-c", "--crc", dest="crc", action="store_true",
                        help="Output xor/checksum for input file")
    parser.add_argument("-m", "--mcu", dest="mcu", choices=MCUS, default="m16a",
                        type=lambda name: MCU_ALIASES.get(name, name),
                        help="Target MCU, selects the image size: %s (default: m16a)" % mcu_help)
    parser.add_argument("-b", "--baudrate", dest="baudrate", type=int, default=19200,
                        help="Baud rate for upload (default: 19200)")
    parser.add_argument("-t", "--trim", dest="trim", action="store_true",
                        help="With -e: write a trimmed .upg (needs bootloader v2.0+). "
                        "With -d: rebuild the full image from a trimmed .upg")
    parser.add_argument("-v", "--verbose", dest="verbose", action="store_true",
                        help="Log every byte exchanged during upload")
    args = parser.parse_args()

    print(TITLE)

    if not args.input_file:
        error("ERROR: Input file required (-i).")
        parser.print_usage(sys.stderr)
        return 1

    if (args.decrypt or args.encrypt) and not args.output_file:
        error("ERROR: Output file required for encryption/decryption (-o).")
        parser.print_usage(sys.stderr)
        return 1

    progress = Progress()
    handler = ProgressLogHandler(progress)
    handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.WARNING,
                        handlers=[handler])

    if args.encrypt:
        print("Encrypting .upg")
    elif args.decrypt:
        print("Decrypting .upg")
    elif args.upload:
        print("Uploading .upg")
    else:
        print("Calculating checksum")

    name, size = MCUS[args.mcu]
    info("MCU", "%s (image 0x%x bytes)" % (name, size))
    info("Input", args.input_file)
    if args.encrypt or args.decrypt:
        info("Output", args.output_file)
        if args.trim:
            info("Trim", "yes (needs bootloader v2.0+)" if args.encrypt else "yes")
    if args.upload:
        info("Serial port", args.upload)
        info("Baudrate", args.baudrate)
    if args.verbose:
        info("Verbose", "yes")

    pad = not (args.decrypt or args.upload)
    try:
        etfw = ET312FirmwareUtils(args.input_file, args.output_file, size, pad)
    except ImageTooBig as err:
        error(too_big_message(err, args.mcu, pad))
        return 1
    except (ValueError, OSError) as err:
        error("ERROR: %s" % err)
        return 1

    try:
        if args.encrypt:
            etfw.encrypt(trim=args.trim)
        elif args.decrypt:
            etfw.decrypt(untrim=args.trim)
        elif args.upload:
            ok = etfw.upload(args.upload, args.baudrate,
                             None if args.verbose else progress)
            progress.end_line()
            if not ok:
                error("ERROR: Upload failed.")
                return 1
            print("Upload complete.")
            return 0
        else:
            crc = etfw.generate_crc()
            info("Checksum", "xor 0x%02x, sum 0x%04x" % (crc[0], crc[1] | (crc[2] << 8)))
    except ImportError as err:
        progress.end_line()
        hint = " (upload requires the pyserial package)" if err.name == "serial" else ""
        error("ERROR: %s%s" % (err, hint))
        return 1
    except (ValueError, OSError) as err:
        progress.end_line()
        error("ERROR: %s" % err)
        return 1
    finally:
        etfw.close()
    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
