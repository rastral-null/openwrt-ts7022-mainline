#
# RTL8197F device profiles
#

# TRANSERV TS-7022 (MTS) - RTL8197F-VG, 128 MB RAM, 16 MB SPI-NOR.
#
# The bootloader looks for the kernel at 0x30000 and the rootfs at 0x270000.
# The kernel partition is 0x240000 bytes, the rootfs partition is 0x390000
# bytes. The "KM70" signature was taken from the stock flash layout.
define Device/transerv_ts7022
  SOC := rtl8197f
  DEVICE_VENDOR := TRANSERV
  DEVICE_MODEL := TS-7022
  IMAGE_SIZE := 5952k
  CVIMG_KERNEL_BURN_ADDR := 0x30000
  CVIMG_LOADER_START_ADDR := 0x80A00000
  CVIMG_CUSTOM_SIGNATURE := KM70
  IMAGES := sysupgrade.bin kernel.bin rootfs.bin full.bin tftp-factory.bin
  IMAGE/sysupgrade.bin := ts7022-full | append-metadata
  IMAGE/full.bin := ts7022-full
  IMAGE/tftp-factory.bin := ts7022-tftp
endef
TARGET_DEVICES += transerv_ts7022
