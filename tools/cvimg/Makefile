#
# Copyright (C) 2007-2020 OpenWrt.org
#
# This is free software, licensed under the GNU General Public License v2.
# See /LICENSE for more information.
#
# cvimg - image packer for the Realtek RTL819x bootloader.
#
# The stock Realtek bootcode (not U-Boot) expects a kernel with a 64-byte
# cvimg header: a 4-byte signature, load address, burn address and payload
# length. The signature is board specific and can be selected with -s.
#
# The tool originally came from firmware-utils in the older rtl8197f fork.
# In upstream OpenWrt firmware-utils is fetched as an external repository,
# so a local host tool is used instead.
#
include $(TOPDIR)/rules.mk

PKG_NAME:=cvimg
PKG_RELEASE:=1

include $(INCLUDE_DIR)/host-build.mk

define Host/Compile
	$(HOSTCC) $(HOST_CFLAGS) -o $(HOST_BUILD_DIR)/cvimg src/cvimg.c
endef

define Host/Install
	$(CP) $(HOST_BUILD_DIR)/cvimg $(STAGING_DIR_HOST)/bin/
endef

define Host/Clean
	rm -f $(STAGING_DIR_HOST)/bin/cvimg
endef

$(eval $(call HostBuild))
