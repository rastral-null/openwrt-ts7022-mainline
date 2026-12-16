# SPDX-License-Identifier: GPL-2.0-only
#
# Images for Realtek RTL819x routers.
#
# The stock Realtek bootcode is not U-Boot. It expects a kernel wrapped in a
# 64-byte cvimg header (tools/cvimg) with a board specific signature. The
# kernel payload is compressed and wrapped by lzma-loader, which the bootcode
# loads at CVIMG_LOADER_START_ADDR and jumps to.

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

# One file for flash from 0x30000: kernel | 0xff padding | rootfs + checksum.
define Build/ts7022-full
	$(TOPDIR)/scripts/ts7022-full-image.py $(IMAGE_KERNEL) $(IMAGE_ROOTFS) $@
endef

# Split the full image into KM70/RM70 records for the bootloader TFTP recovery.
define Build/ts7022-tftp
	$(TOPDIR)/scripts/ts7022-full-image.py $(IMAGE_KERNEL) $(IMAGE_ROOTFS) $@.full
	$(TOPDIR)/scripts/ts7022-tftp-image.py $@.full $@
	rm -f $@.full
endef

define Device/Default
  PROFILES := Default
  DEVICE_DTS :=
  SUPPORTED_DEVICES := $(subst _,$(comma),$(1))
  BLOCKSIZE := 64k
  CVIMG_ROOTFS_BURN_ADDR := 0
  CMDLINE := console=ttyS0,38400n8 root=/dev/mtdblock2 rootfstype=squashfs rootwait
  KERNEL := kernel-bin | lzma | loader-cmdline-compile | cvimg-custom
  KERNEL_INITRAMFS := kernel-bin | lzma | loader-cmdline-compile | cvimg-custom
  IMAGES := sysupgrade.bin kernel.bin rootfs.bin full.bin tftp-factory.bin
  IMAGE/sysupgrade.bin := ts7022-full | append-metadata
  IMAGE/kernel.bin := append-kernel
  IMAGE/rootfs.bin := append-rootfs | rootfs-chksum
  IMAGE/full.bin := ts7022-full
  IMAGE/tftp-factory.bin := ts7022-tftp
endef

include $(SUBTARGET).mk

$(eval $(call BuildImage))
