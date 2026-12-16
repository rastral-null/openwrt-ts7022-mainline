# SPDX-License-Identifier: GPL-2.0-only
#
# Realtek RTL819x router MIPS SoCs (RTL8196E/8197D/8197F).
#
# This is a separate little-endian mipsel target. The upstream realtek
# target is for the big-endian RTL838x/RTL839x/RTL930x switch SoCs.

include $(TOPDIR)/rules.mk

ARCH:=mipsel
BOARD:=rtl819x
BOARDNAME:=Realtek RTL819x MIPS
SUBTARGETS:=rtl8197f
FEATURES:=squashfs gpio ramdisk
DEVICE_TYPE:=basic

KERNEL_PATCHVER:=7.4

define Target/Description
	Build firmware images for Realtek RTL819x based routers.
endef

include $(INCLUDE_DIR)/target.mk

$(eval $(call BuildTarget))
