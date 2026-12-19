#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build one TS-7022 firmware image starting at flash offset 0xa0000.

    kernel FIT | 0xFF padding to 0x280000 | rootfs (squashfs + checksum)
    flash 0x0a0000 ...                       flash 0x320000 ...

The kernel partition is 0xa0000..0x320000 (0x280000) and the rootfs partition
is 0x320000..0x6b0000 (0x390000). The rootfs cannot be placed directly after
the kernel because the partitions are separate.

The rootfs checksum trailer is prepared with the same algorithm as
scripts/rtl819x-rootfs-chksum.py.
"""
import os
import struct
import subprocess
import sys

KERNEL_MAX = 0x280000
ROOTFS_MAX = 0x390000
FIT_MAGIC = b"\xd0\x0d\xfe\xed"


def checksum(data):
    total = 0
    for i in range(0, len(data) - 1, 2):
        total = (total + ((data[i] << 8) | data[i + 1])) & 0xFFFF
    return total


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: ts7022-full-image.py <kernel.bin> <rootfs.squashfs> <output>")
    kern_path, root_path, out_path = sys.argv[1:]

    kern = open(kern_path, "rb").read()
    if len(kern) < 40 or kern[:4] != FIT_MAGIC:
        sys.exit("kernel is not a FIT image: %r" % kern[:4])
    total = struct.unpack(">I", kern[4:8])[0]
    if total != len(kern):
        sys.exit("FIT size field %#x does not match file size %#x" %
                 (total, len(kern)))
    if len(kern) > KERNEL_MAX:
        sys.exit("kernel %d bytes exceeds partition %d" % (len(kern), KERNEL_MAX))

    tmp = out_path + ".rootfs"
    with open(root_path, "rb") as src, open(tmp, "wb") as dst:
        dst.write(src.read())
    chk = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "rtl819x-rootfs-chksum.py")
    subprocess.run([sys.executable, chk, tmp], check=True)
    root = open(tmp, "rb").read()
    os.unlink(tmp)
    if root[:4] not in (b"hsqs", b"sqsh"):
        sys.exit("rootfs is not squashfs")
    if len(root) > ROOTFS_MAX:
        sys.exit("rootfs %d bytes exceeds partition %d" % (len(root), ROOTFS_MAX))
    if checksum(root) != 0:
        sys.exit("rootfs checksum is not zero")

    image = kern + b"\xff" * (KERNEL_MAX - len(kern)) + root
    open(out_path, "wb").write(image)
    print("ts7022-full: kernel %d (spare %d), rootfs %d (spare %d), total %d bytes"
          % (len(kern), KERNEL_MAX - len(kern), len(root),
             ROOTFS_MAX - len(root), len(image)))


if __name__ == "__main__":
    main()
