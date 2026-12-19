# SPDX-License-Identifier: GPL-2.0-only
#
# sysupgrade support for the TRANSERV TS-7022.
#
# sysupgrade.bin is full.bin followed by fwtool metadata:
#   0x000000  U-Boot FIT image (Linux + DTB), padded with 0xff to 0x280000
#   0x280000  rootfs squashfs with the bootloader checksum trailer
#
# New MTD layout: u-boot-spl 0x0..0x20000, factory 0x20000..0x30000 (RO),
# u-boot 0x30000..0xa0000, kernel 0xa0000..0x320000 (0x280000), rootfs
# 0x320000..0x6b0000 (0x390000), rootfs_data 0x6b0000..0x1000000.
#
# The flash layout separates the root filesystem from rootfs_data, so the
# configuration is stored in rootfs_data and not behind the rootfs image.
# The kernel is invalidated first and written last: an interrupted upgrade
# leaves no valid kernel and the board can be recovered via the UART prompt
# and a RAM-loaded U-Boot.

REQUIRE_IMAGE_METADATA=1

# Board variables: KERNEL_SIZE, ROOTFS_SIZE, MAGIC (first 4 bytes of the
# image), SIG (the same signature as text) and MODEL (profile name).
platform_vars() {
	case "$(board_name)" in
	transerv,ts7022)
		KERNEL_SIZE=$((0x280000))
		ROOTFS_SIZE=$((0x390000))
		MAGIC="d00dfeed"
		SIG="FIT"
		MODEL="transerv_ts7022"
		;;
	*)
		return 1
		;;
	esac
}

# Size of the image without the trailing fwtool metadata.
platform_image_size() {
	fwtool -q -T -i /dev/null "$1" | wc -c
}

platform_check_image() {
	local img="$1"
	local size magic sq

	[ "$#" -gt 1 ] && return 1

	platform_vars || {
		v "Unsupported board: $(board_name)."
		return 1
	}

	magic=$(get_magic_long "$img")
	[ "$magic" = "$MAGIC" ] || {
		v "Not a $SIG image: no FIT kernel header (got $magic)."
		v "Use openwrt-*-$MODEL-squashfs-sysupgrade.bin."
		return 1
	}

	sq=$(dd if="$img" bs=4096 skip=$((KERNEL_SIZE / 4096)) count=1 2>/dev/null | \
		hexdump -v -n 4 -e '1/1 "%02x"')
	case "$sq" in
	68737173|73717368) ;;
	*)
		v "No squashfs at offset 0x$(printf '%x' "$KERNEL_SIZE") (got $sq) - this is not a full image."
		return 1
		;;
	esac

	size=$(platform_image_size "$img")
	[ "$size" -gt "$KERNEL_SIZE" ] && \
	[ "$size" -le $((KERNEL_SIZE + ROOTFS_SIZE)) ] || {
		v "Image size $size is out of range."
		return 1
	}

	return 0
}

platform_do_upgrade() {
	local img="$1"
	local kblocks

	platform_vars || exit 1
	kblocks=$((KERNEL_SIZE / 4096))

	# Drop the fwtool metadata trailer before writing to flash.
	fwtool -q -t -i /dev/null "$img"

	sync
	echo 3 > /proc/sys/vm/drop_caches

	v "Invalidating kernel (interrupted upgrade -> recover over TFTP/UART)..."
	mtd erase kernel || exit 1

	# rootfs_data is a separate partition and is not touched by mtd write.
	v "Writing rootfs..."
	dd if="$img" bs=4096 skip=$kblocks 2>/dev/null | mtd write - rootfs || exit 1

	v "Writing kernel..."
	dd if="$img" bs=4096 count=$kblocks 2>/dev/null | mtd write - kernel || exit 1

	# Erase the old JFFS2 last, after the kernel, so a fresh filesystem is
	# created by platform_copy_config and old partitions inside the enlarged
	# rootfs_data area are reclaimed by JFFS2 garbage collection.
	v "Erasing rootfs_data..."
	mtd erase rootfs_data || exit 1
}

# Store the saved configuration in rootfs_data; mount_root moves it into the
# overlay and preinit restores it on the next boot.
platform_copy_config() {
	v "Saving config to rootfs_data..."
	mtd jffs2write "$UPGRADE_BACKUP" rootfs_data
}
