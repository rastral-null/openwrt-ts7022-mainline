# SPDX-License-Identifier: GPL-2.0-only
#
# Images for Realtek RTL819x routers.
#
# The board now boots through U-Boot: the kernel partition contains a FIT
# image (LZMA-compressed Linux 7.4 kernel + external TS-7022 DTB) loaded and
# started with U-Boot bootm.

include $(TOPDIR)/rules.mk
include $(INCLUDE_DIR)/image.mk

DEVICE_VARS += CVIMG_KERNEL_BURN_ADDR CVIMG_LOADER_START_ADDR
DEVICE_VARS += CVIMG_CUSTOM_SIGNATURE CVIMG_ROOTFS_BURN_ADDR

KERNEL_LOADADDR := 0x80100000

# The loader relocates itself from 0x80a00000 to LZMA_TEXT_START before
# decompressing the kernel to KERNEL_LOADADDR. The initramfs kernel is larger,
# so its loader is placed above the expected decompressed image.
LZMA_TEXT_START_MAIN := 0x81000000
LZMA_TEXT_START_INITRAMFS := 0x82000000

define Build/loader-common
	rm -rf $@.src
	$(MAKE) -C lzma-loader \
		PKG_BUILD_DIR="$@.src" \
		TARGET_DIR="$(dir $@)" LOADER_NAME="$(notdir $@)" \
		BOARD="$(DEVICE_NAME)" \
		SUBTARGET="$(SUBTARGET)" \
		LZMA_TEXT_START=$(if $(findstring initramfs,$(notdir $@)),$(LZMA_TEXT_START_INITRAMFS),$(LZMA_TEXT_START_MAIN)) \
		LOADADDR=$(KERNEL_LOADADDR) \
		$(1) compile loader.bin
	mv "$@.bin" "$@"
	rm -rf $@.src
endef

define Build/loader-cmdline-compile
	$(call Build/loader-common,LOADER_DATA="$@" KERNEL_CMDLINE="$(CMDLINE)")
endef

define Build/cvimg
	$(STAGING_DIR_HOST)/bin/cvimg \
		-i $@ \
		-o $@.new \
		$(1) && mv $@.new $@ || rm -f $@
endef

define Build/cvimg-custom
	$(call Build/cvimg, \
		-e $(CVIMG_LOADER_START_ADDR) \
		-b $(CVIMG_KERNEL_BURN_ADDR) \
		-s $(CVIMG_CUSTOM_SIGNATURE) \
		$(1))
endef

# The bootloader verifies a 16-bit checksum over the rootfs trailer at a fixed
# offset and restores the stock firmware if it does not match. The trailer
# format is implemented by scripts/rtl819x-rootfs-chksum.py.
define Build/rootfs-chksum
	$(TOPDIR)/scripts/rtl819x-rootfs-chksum.py $@
endef

# Build the FIT kernel image from the raw Linux binary and the board DTB.
define Build/ts7022-fit
	$(TOPDIR)/scripts/ts7022-fit-image.py $@ \
		$(LINUX_DIR)/arch/mips/boot/dts/realtek/transerv_ts7022.dtb \
		$@.new $(STAGING_DIR_HOST)/bin/lzma $(STAGING_DIR_HOST)/bin/mkimage
	mv $@.new $@
endef

# One file for the firmware area from 0xa0000: FIT | 0xff padding | rootfs + checksum.
define Build/ts7022-full
	$(TOPDIR)/scripts/ts7022-full-image.py $(IMAGE_KERNEL) $(IMAGE_ROOTFS) $@
endef

define Device/Default
  PROFILES := Default
  DEVICE_DTS :=
  SUPPORTED_DEVICES := $(subst _,$(comma),$(1))
  BLOCKSIZE := 64k
  CVIMG_ROOTFS_BURN_ADDR := 0
  CMDLINE := console=ttyS0,38400n8 root=/dev/mtdblock4 rootfstype=squashfs rootwait
  KERNEL := kernel-bin | ts7022-fit
  KERNEL_INITRAMFS := kernel-bin | ts7022-fit
  IMAGES := sysupgrade.bin kernel.bin rootfs.bin full.bin
  IMAGE/sysupgrade.bin := ts7022-full | append-metadata
  IMAGE/kernel.bin := append-kernel
  IMAGE/rootfs.bin := append-rootfs | rootfs-chksum
  IMAGE/full.bin := ts7022-full
endef

include $(SUBTARGET).mk

$(eval $(call BuildImage))
