#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a squashfs rootfs image the way the RTL819x bootloader expects.

The bootloader reads the first 16 bytes of the rootfs partition, checks for
the squashfs magic ("hsqs" or "sqsh"), takes the length from the big-endian
field at offset 8 and adds 642. It then sums 16-bit words over that length
and expects zero. On mismatch it reports "rootfs checksum error" and restores
the stock image from bank 2.

The field at squashfs offset 8 normally holds the build time. The vendor
stores the padded image length minus 640 there; the checked length also
includes the two-byte checksum itself. Data is padded with zeroes to a 4096
byte boundary.
"""
import struct
import sys

ALIGNMENT = 4096
FIELD_ADJUST = 640
TRAILER = 2


def checksum(data):
    total = 0
    for i in range(0, len(data) - 1, 2):
        total = (total + ((data[i] << 8) | data[i + 1])) & 0xFFFF
    if len(data) % 2:
        total = (total + (data[-1] << 8)) & 0xFFFF
    return total


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: rtl819x-rootfs-chksum.py <file>")
    path = sys.argv[1]
    raw = open(path, "rb").read()

    if raw[:4] not in (b"hsqs", b"sqsh"):
        sys.exit("not squashfs: magic %r" % raw[:4])

    used = struct.unpack("<Q", raw[40:48])[0]
    if used == 0 or used > len(raw):
        sys.exit("invalid superblock: bytes_used=%d, image size=%d" %
                 (used, len(raw)))

    padded = ((used + ALIGNMENT - 1) // ALIGNMENT) * ALIGNMENT
    body = bytearray(raw[:used] + b"\x00" * (padded - used))
    struct.pack_into(">I", body, 8, padded - FIELD_ADJUST)

    trailer = (-checksum(bytes(body))) & 0xFFFF
    image = bytes(body) + struct.pack(">H", trailer)

    # Self-check using the same calculation as the bootloader.
    field = struct.unpack(">I", image[8:12])[0]
    checked = field + FIELD_ADJUST + TRAILER
    if checked != len(image):
        sys.exit("length mismatch: field gives %d, image is %d" %
                 (checked, len(image)))
    if checksum(image[:checked]) != 0:
        sys.exit("self-check failed: 0x%04X" % checksum(image[:checked]))

    open(path, "wb").write(image)
    print("rootfs-chksum: used 0x%X, padded to 0x%X, field 0x%X, checksum 0x%04X"
          % (used, padded, padded - FIELD_ADJUST, trailer))


if __name__ == "__main__":
    main()
