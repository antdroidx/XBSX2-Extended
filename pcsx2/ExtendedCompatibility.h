// SPDX-License-Identifier: GPL-3.0+
// NCAA NEXT compatibility policies shared by the VM, renderer, and host tests.
#pragma once

#include <cstddef>
#include <cstdint>
#include <string_view>

namespace ExtendedCompatibility
{
	constexpr bool UsesLegacyTextureHashing(int method, std::string_view serial)
	{
		return method == 1 || (method != 2 && serial == "SLUS-21214");
	}

	constexpr bool UseExtendedMemory(bool configured, bool automatic, std::string_view serial)
	{
		return configured || (automatic && serial == "SLUS-21214");
	}

	constexpr bool IsRAMOffset(std::uintptr_t offset, std::size_t exposed_ram)
	{
		return offset < exposed_ram;
	}

	constexpr bool UseLegacyReplacementOpacity(bool legacy, bool replacement, bool texture_alpha,
		bool blend_enabled, bool aa1, bool pabe, bool shuffle, bool color_clamp,
		std::uint32_t a, std::uint32_t b, std::uint32_t c, std::uint32_t d)
	{
		return legacy && replacement && texture_alpha && blend_enabled && !aa1 && !pabe &&
		       !shuffle && color_clamp && a == 0 && b == 1 && c == 0 && d == 1;
	}
} // namespace ExtendedCompatibility
