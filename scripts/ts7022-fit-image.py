#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the TS-7022 FIT image (Linux 7.4 + external board DTB).

usage: ts7022-fit-image.py <vmlinux.bin> <board.dtb> <out.itb> <lzma> <mkimage>
"""
import os
import struct
import subprocess
import sys
import tempfile

LOAD_ADDR = 0x80100000
KERNEL_MAX = 0x280000


def main():
    if len(sys.argv) != 6:
        sys.exit("usage: ts7022-fit-image.py <vmlinux> <dtb> <out> <lzma> <mkimage>")
    vmlinux, dtb, out, lzma, mkimage = sys.argv[1:]

    with open(vmlinux, "rb") as f:
        kernel = f.read()
    if len(kernel) < 1024 or kernel[:4] == b"\x7fELF":
        sys.exit("input kernel is not a raw MIPS Linux binary")

    work = tempfile.mkdtemp(prefix="ts7022-fit-")
    kern_lzma = os.path.join(work, "vmlinux.bin.lzma")
    its = os.path.join(work, "ts7022.its")
    tmp_out = out + ".tmp"

    subprocess.run([lzma, "e", vmlinux, kern_lzma], check=True)

    its_text = f"""/dts-v1/;

/ {{
\tdescription = "TRANSERV TS-7022 Linux 7.4";
\t#address-cells = <1>;

\timages {{
\t\tkernel-1 {{
\t\t\tdescription = "Linux 7.4.0-rc4";
\t\t\tdata = /incbin/("{kern_lzma}");
\t\t\ttype = "kernel";
\t\t\tarch = "mips";
\t\t\tos = "linux";
\t\t\tcompression = "lzma";
\t\t\tload = <0x{LOAD_ADDR:08x}>;
\t\t\tentry = <0x{LOAD_ADDR:08x}>;
\t\t\thash-1 {{
\t\t\t\talgo = "sha256";
\t\t\t}};
\t\t\thash-2 {{
\t\t\t\talgo = "crc32";
\t\t\t}};
\t\t}};

\t\tfdt-1 {{
\t\t\tdescription = "TRANSERV TS-7022 device tree";
\t\t\tdata = /incbin/("{os.path.abspath(dtb)}");
\t\t\ttype = "flat_dt";
\t\t\tarch = "mips";
\t\t\tcompression = "none";
\t\t\thash-1 {{
\t\t\t\talgo = "sha256";
\t\t\t}};
\t\t\thash-2 {{
\t\t\t\talgo = "crc32";
\t\t\t}};
\t\t}};
\t}};

\tconfigurations {{
\t\tdefault = "config-1";
\t\tconfig-1 {{
\t\t\tdescription = "TS-7022 Linux + DTB";
\t\t\tkernel = "kernel-1";
\t\t\tfdt = "fdt-1";
\t\t}};
\t}};
}};
"""
    with open(its, "w") as f:
        f.write(its_text)

    subprocess.run([mkimage, "-f", its, tmp_out], check=True)
    data = open(tmp_out, "rb").read()
    if len(data) < 40 or data[:4] != b"\xd0\x0d\xfe\xed":
        sys.exit("mkimage did not produce a FIT image")
    total = struct.unpack(">I", data[4:8])[0]
    if total != len(data):
        sys.exit("FIT total size mismatch: header %d, file %d" % (total, len(data)))
    if len(data) > KERNEL_MAX:
        sys.exit("FIT %d bytes exceeds kernel partition %d" % (len(data), KERNEL_MAX))
    os.replace(tmp_out, out)
    for p in (kern_lzma, its):
        os.unlink(p)
    os.rmdir(work)
    print("ts7022-fit: kernel %d, lzma %d, FIT %d bytes (spare %d)" %
          (len(kernel), os.path.getsize(vmlinux), len(data), KERNEL_MAX - len(data)))


if __name__ == "__main__":
    main()
