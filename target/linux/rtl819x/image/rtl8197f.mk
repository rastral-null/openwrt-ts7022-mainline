#
# RTL8197F device profiles
#

# TRANSERV TS-7022 (MTS) - RTL8197F-VG, 128 MB RAM, 16 MB SPI-NOR.
#
# New layout: u-boot-spl 0x0..0x20000, factory 0x20000..0x30000 (RO),
# u-boot 0x30000..0xa0000, kernel 0xa0000..0x320000 (0x280000),
# rootfs 0x320000..0x6b0000 (0x390000), rootfs_data 0x6b0000..0x1000000.
# The kernel partition holds the U-Boot FIT image (no legacy cvimg header).
define Device/transerv_ts7022
  SOC := rtl8197f
  DEVICE_VENDOR := TRANSERV
  DEVICE_MODEL := TS-7022
  IMAGE_SIZE := 6208k
  IMAGES := sysupgrade.bin kernel.bin rootfs.bin full.bin
  IMAGE/sysupgrade.bin := ts7022-full | append-metadata
  IMAGE/full.bin := ts7022-full
endef
TARGET_DEVICES += transerv_ts7022
