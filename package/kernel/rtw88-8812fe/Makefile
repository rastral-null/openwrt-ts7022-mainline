include $(TOPDIR)/rules.mk
include $(INCLUDE_DIR)/kernel.mk

PKG_NAME:=rtw88-8812fe
PKG_RELEASE:=1
PKG_LICENSE:=GPL-2.0-only

include $(INCLUDE_DIR)/package.mk

define Build/Compile
endef

define KernelPackage/rtw88-8812fe
  SUBMENU:=Wireless Drivers
  TITLE:=Realtek RTL8812FE PCIe support (in-kernel rtw88)
  DEPENDS:=@TARGET_rtl819x +@DRIVER_11AC_SUPPORT
  FILES:= \
	$(LINUX_DIR)/lib/crypto/libarc4.ko \
	$(LINUX_DIR)/net/wireless/cfg80211.ko \
	$(LINUX_DIR)/net/mac80211/mac80211.ko \
	$(LINUX_DIR)/drivers/net/wireless/realtek/rtw88/rtw88_core.ko \
	$(LINUX_DIR)/drivers/net/wireless/realtek/rtw88/rtw88_pci.ko \
	$(LINUX_DIR)/drivers/net/wireless/realtek/rtw88/rtw88_8812f.ko \
	$(LINUX_DIR)/drivers/net/wireless/realtek/rtw88/rtw88_8812fe.ko
  AUTOLOAD:=$(call AutoProbe,libarc4 cfg80211 mac80211 rtw88_core rtw88_pci rtw88_8812f rtw88_8812fe)
endef

define KernelPackage/rtw88-8812fe/description
  In-kernel rtw88 driver for the Realtek RTL8812FE PCIe 802.11ac radio.
endef

$(eval $(call KernelPackage,rtw88-8812fe))
