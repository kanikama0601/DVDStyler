// SPDX-FileCopyrightText: © Alex Thüring
// SPDX-License-Identifier: GPL-2.0-or-later

#ifndef FONT_UTILS_H
#define FONT_UTILS_H

#include <wx/string.h>

/**
 * Returns the font family to draw the given text with: the given family, if it
 * has all characters of the text, otherwise one that comes with the system and
 * has them.
 *
 * On Windows and macOS wxSVG draws text with exactly the given font, without
 * taking missing characters (e.g. Japanese ones in Tahoma) from other fonts.
 * No font with Japanese characters comes with both systems, so the family has
 * to be selected at run time.
 */
wxString GetFontFamilyForText(const wxString& family, const wxString& text);

#endif // FONT_UTILS_H
