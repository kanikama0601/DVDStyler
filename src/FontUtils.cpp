// SPDX-FileCopyrightText: © Alex Thüring
// SPDX-License-Identifier: GPL-2.0-or-later

#include "FontUtils.h"

#if defined(__WXMSW__) || defined(__WXMAC__)
#include <wx/font.h>
#include <vector>
#ifdef __WXMSW__
#include <wx/msw/wrapwin.h>
#else
#include <CoreText/CoreText.h>
#endif

// Fonts that come with the system, in order of preference
static const char* const SYSTEM_FONTS[] = {
#ifdef __WXMSW__
	"Yu Gothic UI", "Meiryo", "MS PGothic", // Japanese
	"Microsoft YaHei", "Microsoft JhengHei", // Chinese
	"Malgun Gothic", // Korean
	"Segoe UI", "Tahoma"
#else
	"Hiragino Sans", "Hiragino Kaku Gothic ProN", // Japanese
	"PingFang SC", "PingFang TC", // Chinese
	"Apple SD Gothic Neo", // Korean
	"Arial Unicode MS"
#endif
};

/** Returns the number of characters, that the font itself doesn't have */
static int CountMissingChars(const wxString& family, const wxString& text) {
	wxFont font(20, wxFONTFAMILY_DEFAULT, wxFONTSTYLE_NORMAL, wxFONTWEIGHT_NORMAL, false, family);
	// UTF-16 without spaces and line breaks
	std::vector<wxUint16> chars;
	for (wxString::const_iterator it = text.begin(); it != text.end(); ++it) {
		wxUint32 c = (*it).GetValue();
		if (c <= 0x20 || c == 0x3000)
			continue;
		if (c >= 0x10000) {
			chars.push_back(0xD800 + ((c - 0x10000) >> 10));
			chars.push_back(0xDC00 + ((c - 0x10000) & 0x3FF));
		} else
			chars.push_back(c);
	}
	if (chars.empty())
		return 0;
	std::vector<wxUint16> glyphs(chars.size(), 0);
#ifdef __WXMSW__
	const wxUint16 missing = 0xFFFF;
	HDC dc = CreateCompatibleDC(NULL);
	HGDIOBJ oldFont = SelectObject(dc, (HFONT) font.GetResourceHandle());
	DWORD res = GetGlyphIndicesW(dc, (LPCWSTR) &chars[0], (int) chars.size(), (LPWORD) &glyphs[0],
			GGI_MARK_NONEXISTING_GLYPHS);
	SelectObject(dc, oldFont);
	DeleteDC(dc);
	if (res == GDI_ERROR)
		return (int) chars.size();
#else
	const wxUint16 missing = 0;
	CTFontGetGlyphsForCharacters(font.OSXGetCTFont(), &chars[0], &glyphs[0], chars.size());
#endif
	int count = 0;
	for (size_t i = 0; i < chars.size(); i++) {
		// a surrogate pair has its glyph at the first half
		if (glyphs[i] == missing && (chars[i] & 0xFC00) != 0xDC00)
			count++;
	}
	return count;
}

wxString GetFontFamilyForText(const wxString& family, const wxString& text) {
	if (text.IsAscii())
		return family;
	wxString result = family;
	int minMissing = CountMissingChars(family, text);
	for (size_t i = 0; i < WXSIZEOF(SYSTEM_FONTS) && minMissing > 0; i++) {
		int missing = CountMissingChars(SYSTEM_FONTS[i], text);
		if (missing < minMissing) {
			minMissing = missing;
			result = SYSTEM_FONTS[i];
		}
	}
	return result;
}

#else

wxString GetFontFamilyForText(const wxString& family, const wxString& WXUNUSED(text)) {
	return family; // pango takes missing characters from other fonts
}

#endif
