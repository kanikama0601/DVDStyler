#!/usr/bin/env python3
"""Writes the menu templates (../templates/<category>/*.dvdt).

Every background gets one design with a start menu and a title (or chapter)
selection, for 16:9 (...WS.dvdt) and for 4:3 (the same picture, cropped).
The .png previews next to them are made by DVDStyler, see README.md.
"""
import re
import xml.sax.saxutils as sax
from pathlib import Path

from make_buttons import BUTTONS

ROOT = Path(__file__).resolve().parent.parent
W = 720

# name: category, layout, text colour, shadow behind the title (or None),
#   start menu button + changes, photo button + changes, caption colour,
#   icon colours (circle, glyph), selection colour, pressed colour, font
WHITE, NAVY = "#ffffff", "#12305a"
DESIGNS = {
    "01_soft_waves": ("Basic", "split", NAVY, None, "card", {}, "photo-caption", {}, "#1b2a41",
                      (NAVY, WHITE), "#007bff", "#ff8a00", "sans-serif"),
    "02_aurora": ("Basic", "center", WHITE, "#0b1030", "glass", {}, "photo-title", {"bar": {"fill": "#0b1030"}}, WHITE,
                  ("#5b3df5", WHITE), "#5ff2e3", "#ff7ac6", "sans-serif"),
    "03_peach_gradient": ("Basic", "left", "#5b2a4a", None, "capsule", {"body": {"fill": "#5b2a4a"}}, "photo-caption", {}, "#5b2a4a",
                          ("#5b2a4a", WHITE), "#ff5c8a", "#ff9f1c", "sans-serif"),
    "04_contour": ("Nature", "left", WHITE, "#081522", "outline", {"body": {"stroke": "#6fd6d2"}}, "photo-caption",
                   {"frame": {"stroke": "#6fd6d2", "stroke-width": "2"}}, "#e6f7f6", ("#6fd6d2", "#14213d"), "#ffb86b", "#ffffff", "sans-serif"),
    "05_natural": ("Nature", "split", "#4a4034", None, "capsule", {"body": {"fill": "#66785c"}}, "photo-print", {}, "#4a4034",
                   ("#b5694a", WHITE), "#e08a3c", "#b5342a", "sans-serif"),
    "06_paper_sea": ("Nature", "center", "#0b4a5c", None, "solid", {"body": {"fill": "#14708a"}}, "photo-caption", {}, "#0b3a48",
                     ("#14708a", WHITE), "#ff8a5c", "#ffd23f", "sans-serif"),
    "07_slate_panels": ("Basic", "left", WHITE, "#10151b", "side-bar", {}, "photo", {"frame": {"stroke": "#c9d2dc", "stroke-width": "2"}},
                        WHITE, ("#ff7a59", WHITE), "#ff7a59", "#ffffff", "sans-serif"),
    "08_sunset_hills": ("Nature", "bottom", WHITE, "#3b2a72", "glass", {}, "photo-title", {"bar": {"fill": "#331d4b"}}, WHITE,
                        ("#331d4b", WHITE), "#ffe08a", "#ffffff", "sans-serif"),
    "09_indigo_wagara": ("Basic", "center", "#f4e9cb", "#0a1226", "double-line", {"body": {"stroke": "#d8c08a", "fill": "#14234a"}, "inner": {"stroke": "#d8c08a"}},
                         "photo-caption", {"frame": {"stroke": "#d8c08a", "stroke-width": "2"}}, "#f4e9cb", ("#d8c08a", "#14234a"), "#ff6f61", "#ffffff", "serif"),
    "10_gold_arcs": ("Basic", "center", "#f4e3b8", "#000000", "double-line", {}, "photo", {"frame": {"stroke": "#d8b46a", "stroke-width": "2"}},
                     "#f4e3b8", ("#d8b46a", "#1a1a1e"), "#ffffff", "#ff8f6b", "serif"),
    "11_confetti": ("Birthday", "center", "#33305a", None, "candy", {"body": {"fill": "#4d7cff"}, "shadow": {"fill": "#2b50bd"}}, "photo-pop",
                    {"shadow": {"fill": "#ffb703"}, "frame": {"stroke": "#33305a"}}, "#33305a", ("#ff5d8f", WHITE), "#ff8a00", "#21c4b5", "sans-serif"),
    "12_memphis": ("Pop", "left", "#1d1d3b", None, "pop", {"body": {"fill": WHITE}}, "photo-pop", {}, "#1d1d3b",
                   ("#1d1d3b", "#ffd23f"), "#ff3d81", "#7b5cff", "sans-serif"),
    "13_sunburst": ("Pop", "center", WHITE, "#0b5f8f", "pop", {"body": {"fill": "#ffeb3b"}}, "photo-pop", {"shadow": {"fill": "#ff5fa2"}}, "#0d2b45",
                    ("#ff5fa2", WHITE), "#ff3d3d", "#ffffff", "sans-serif"),
    "14_retro_stripes": ("Pop", "left", "#264653", None, "capsule", {"body": {"fill": "#e76f51"}}, "photo-print", {}, "#264653",
                         ("#2a9d8f", WHITE), "#264653", "#e9c46a", "sans-serif"),
    "15_candy_sky": ("Pop", "split", "#3c4a8c", None, "sticker", {"body": {"fill": "#ff7fa8"}}, "photo-caption", {}, "#3c4a8c",
                     ("#ff8fb1", WHITE), "#6a5cff", "#ffb703", "sans-serif"),
    "16_bubbles": ("Pop", "center", WHITE, "#4b2a8f", "sticker", {"body": {"fill": "#7a4dff"}}, "photo-caption", {}, WHITE,
                   (WHITE, "#7a4dff"), "#ffe45c", "#5ff2e3", "sans-serif"),
    "17_daisies": ("Pop", "center", "#1f5c4a", None, "sticker", {"body": {"fill": "#2f9e7a"}}, "photo-caption", {}, "#1f5c4a",
                   ("#ffb703", WHITE), "#ff7a1a", "#ff5d8f", "sans-serif"),
    "18_balloons": ("Birthday", "center", "#5a3d6b", None, "candy", {}, "photo-caption", {}, "#5a3d6b",
                    ("#6a8dff", WHITE), "#6a5cff", "#ffb703", "sans-serif"),
    "19_sports": ("Miscellaneous", "center", WHITE, "#7a1a00", "solid", {"body": {"fill": "#1b1f3b"}}, "photo-title", {"bar": {"fill": "#1b1f3b"}}, WHITE,
                  ("#1b1f3b", WHITE), "#ffe600", "#ffffff", "sans-serif"),
    "20_sakura": ("Seasons", "center", "#8a2f55", None, "capsule", {"body": {"fill": "#e0558a"}}, "photo-caption", {}, "#6d2745",
                  ("#e0558a", WHITE), "#8a2f55", "#ffb703", "sans-serif"),
    "21_summer_beach": ("Seasons", "left", "#0b4a72", None, "sticker", {"body": {"fill": "#1f8fd0"}}, "photo-print", {}, "#0b4a72",
                        ("#ff7f6e", WHITE), "#ff7a1a", "#ffe600", "sans-serif"),
    "22_autumn": ("Seasons", "center", "#6b3216", None, "solid", {"body": {"fill": "#b5452c"}}, "photo-print", {}, "#6b3216",
                  ("#b5452c", WHITE), "#f2a541", "#6b3216", "sans-serif"),
    "23_winter": ("Seasons", "center", WHITE, "#16305a", "glass", {"body": {"fill": "#16305a", "fill-opacity": "0.45"}}, "photo-title", {"bar": {"fill": "#16305a"}}, WHITE,
                  ("#16305a", WHITE), "#ffe08a", "#ffffff", "sans-serif"),
    "24_christmas": ("Christmas", "center", WHITE, "#04170f", "capsule", {"body": {"fill": "#c9283e"}}, "photo-caption", {}, WHITE,
                     ("#c9283e", WHITE), "#ffd76a", "#ffffff", "sans-serif"),
    "25_wedding": ("Wedding", "center", "#6b5a3a", None, "double-line", {"body": {"stroke": "#b08a46", "fill": WHITE, "fill-opacity": "0.75"}, "inner": {"stroke": "#b08a46"}, "gText": {"fill": "#6b5a3a"}},
                   "photo-caption", {"frame": {"stroke": "#c9a25e", "stroke-width": "3"}}, "#6b5a3a", ("#b08a46", WHITE), "#d9738c", "#6f8f69", "serif"),
    "26_hearts": ("Love", "left", "#a62454", None, "candy", {"body": {"fill": "#ff5c8a"}}, "photo-print", {}, "#a62454",
                  ("#ff5c8a", WHITE), "#a62454", "#ffffff", "sans-serif"),
    "27_travel": ("Travel", "split", "#225563", None, "card", {"body": {"stroke": "#2f6f7e"}, "icon": {"fill": "#e2744a", "stroke": "#e2744a"}},
                  "photo-print", {}, "#225563", ("#2f6f7e", WHITE), "#e2744a", "#ffb703", "sans-serif"),
    "28_cinema": ("Miscellaneous", "center", "#ffe9b8", "#000000", "double-line", {"body": {"stroke": "#e3b65b", "fill": "#2a0a12"}, "inner": {"stroke": "#e3b65b"}},
                  "photo-film", {}, WHITE, ("#e3b65b", "#2a0a12"), "#ffffff", "#ff8f6b", "serif"),
}


def restyle(svg, id_, changes):
    """Changes style properties of the element with this id."""
    def repl(m):
        style = dict(p.split(":", 1) for p in m.group(3).split(";") if p)
        style.update(changes)
        return m.group(1) + m.group(2) + ";".join(f"{k}:{v}" for k, v in style.items()) + '"'
    svg, n = re.subn(rf'(<\w+ id="{id_}"[^>]*?)( style=")([^"]*)"', repl, svg)
    assert n == 1, (id_, n)
    return svg


class Menu:
    def __init__(self, height, design, bg):
        self.h, self.design, self.bg = height, design, bg
        self.defs, self.uses, self.info = [], {"object": [], "button": []}, []

    def add(self, kind, name, rect, action=None, text=None, changes=None, size=None, source=None):
        ids = self.uses[kind]
        id_ = f"{'obj' if kind == 'object' else 'button'}{len(ids) + 1:02d}"
        xml = source or BUTTONS[(kind, name)]
        attrs, svg = re.search(r"<svg ([^>]*)>\n(.*)\n\t</svg>\n\t<parameters>", xml, re.S).groups()
        box = re.search(r'viewBox="[^"]*"', attrs)
        for el, ch in (changes or {}).items():
            svg = restyle(svg, el, ch)
        if size:
            svg = restyle(svg, "text", {"font-size": size, "font-family": self.design[12]})
        if text:
            svg = re.sub(r'(<text [^>]*>)[^<]*', lambda m: m.group(1) + sax.escape(text), svg)
        x, y, w, h = (round(v) for v in rect)
        self.defs.append(f'<svg id="s_{id_}"{" " + box.group(0) if box else ""}>\n{svg}\n</svg>')
        ids.append(f'<use x="{x}" y="{y}" width="{w}" height="{h}" id="{id_}" xlink:href="#s_{id_}"/>')
        hl, sel = self.design[10:12]
        out = f'<{kind} id="{id_}">\n' + (f"\t<action {action}/>\n" if action else "") + f"\t<filename>{name}.xml</filename>\n"
        if kind == "button":
            out += f'\t<parameter name="highlight" normal="none" highlighted="{hl}" selected="{sel}"/>\n'
        self.info.append(out + f"</{kind}>")

    def text(self, text, rect, size, align="middle"):
        ink, shadow, font = self.design[2], self.design[3], self.design[12]
        vis = f"fill:{shadow};visibility:visible" if shadow else "fill:#404040;visibility:hidden"
        x = {"middle": "50%", "start": "4"}[align]
        svg = (f'<defs>\n\t<filter id="shadowFilter">\n\t\t<feGaussianBlur stdDeviation="3"/>\n\t</filter>\n</defs>\n'
               '<rect id="background" x="0" y="0" width="100%" height="100%" style="fill:none"/>\n'
               f'<use id="shadow" xlink:href="#text" x="2" y="2" style="{vis};filter:url(#shadowFilter)"/>\n'
               f'<g id="main" style="fill:{ink};stroke:none">\n\t<text id="text" x="{x}" y="50%" '
               f'style="font-family:{font};font-size:{size};font-weight:bold" '
               f'text-anchor="{align}" dominant-baseline="middle">{sax.escape(text)}</text>\n</g>')
        self.add("object", "text-v2", rect, source=f"<svg >\n{svg}\n\t</svg>\n\t<parameters>")

    def xml(self, aspect):
        return (f'<menu aspectRatio="{aspect}" rememberLastButton="-1">\n<svg width="{W}" height="{self.h}">\n'
                f'<rect width="{W}" height="{self.h}" id="backgroundColour" style="fill:#000000"/>\n'
                f'<image width="{W}" height="{self.h}" id="background" xlink:href="{self.bg}.jpg" preserveAspectRatio="xMidYMid slice"/>\n'
                '<defs id="defs">\n' + "\n".join(self.defs) + '\n</defs>\n<g id="objects">\n' + "\n".join(self.uses["object"])
                + '\n</g>\n<g id="buttons">\n' + "\n".join(self.uses["button"]) + "\n</g>\n</svg>\n"
                + "\n".join(self.info) + "\n</menu>")


PLAY_ALL = 'tsi="0" pgci="1" playAll="true"'


def start_menu(bg, h):
    d = DESIGNS[bg]
    layout, button, changes = d[1], d[4], d[5]
    m = Menu(h, d, bg)
    photo = {"frame": {"stroke": WHITE}}
    bh = 50
    if layout == "split":
        m.text("$DiscTitle", (40, h * .10, 640, 60), 42)
        pw, ph = 306, 306 * (.64 if h == 405 else .76)
        cy = h * .60
        m.add("object", "photo", (46, cy - ph / 2, pw, ph), changes=photo)
        spots = [(384, cy - bh - 9, 284, bh), (384, cy + 9, 284, bh)]
    elif layout == "left":
        m.text("$DiscTitle", (50, h * .17, 620, 60), 42, "start")
        pw, ph = 300, 300 * (.64 if h == 405 else .76)
        cy = h * .60
        m.add("object", "photo", (370, cy - ph / 2, pw, ph), changes=photo)
        spots = [(52, cy - bh - 9, 256, bh), (52, cy + 9, 256, bh)]
    elif layout == "center":
        m.text("$DiscTitle", (40, h * .27, 640, 66), 46)
        spots = [(224, h * .53, 272, bh), (224, h * .53 + bh + 16, 272, bh)]
    else:   # bottom
        m.text("$DiscTitle", (40, h * .30, 640, 66), 46)
        spots = [(88, h * .72, 260, bh), (372, h * .72, 260, bh)]
    for rect, action, text in zip(spots, (PLAY_ALL, 'pgci="2"'), ("Play all", "Select title")):
        m.add("button", button, rect, action, text, changes, 20)
    return m


def select_menu(bg, h):
    d = DESIGNS[bg]
    button, changes, photo, photo_changes, caption, (disc, glyph) = d[4:10]
    m = Menu(h, d, bg)
    wide = h == 405
    m.text("Select title", (110, h * .048, 500, 36), 26)
    w, rows, ph = 196, ((60, 199) if wide else (80, 272)), (134 if wide else 184)
    photo_changes = dict(photo_changes)
    has_text = 'id="text"' in BUTTONS[("button", photo)]
    if has_text:
        photo_changes["gText"] = {"fill": "#3b3b45" if photo == "photo-print" else caption}
    for i in range(6):
        m.add("button", photo, (48 + (i % 3) * 214, rows[i // 3], w, ph), f'tsi="0" pgci="{2 * i + 1}"',
              f"{i + 1:02d}" if has_text else None, photo_changes, 17 if has_text else None)
    if button == "card":   # its play icon would be wrong next to "Back"
        button = "solid"
        border = d[5].get("body", {}).get("stroke", NAVY)
        changes = {"body": {"fill": WHITE, "stroke": border, "stroke-width": "3"}, "gText": {"fill": NAVY}}
    y, nh = (343, 40) if wide else (468, 42)
    m.add("button", button, (48, y, 150, nh), 'pgci="0"', "Back", changes, 15)
    nav = {"body": {"fill": disc}, "icon": {"stroke": glyph}}
    m.add("button", "icon-previous", (312, y, nh, nh), 'pgci="200"', changes=nav)
    m.add("button", "icon-next", (408 - nh, y, nh, nh), 'pgci="4"', changes=nav)
    m.add("button", button, (522, y, 150, nh), PLAY_ALL, "Play all", changes, 15)
    return m


def template(bg, wide):
    h, aspect = (405, 2) if wide else (540, 1)
    video = '<video aspect="16:9" widescreen="nopanscan"/>' if wide else '<video aspect="4:3"/>'
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<!-- written by design/make_templates.py -->\n'
            f'<dvdstyler format="4" videoFormat="2" audioFormat="3" aspectRatio="{aspect}">\n<vmgm>\n<menus>\n{video}\n'
            f'<pgc entry="title">\n<vob pause="inf">\n{start_menu(bg, h).xml(aspect)}\n</vob>\n</pgc>\n'
            f'<pgc>\n<vob pause="inf">\n{select_menu(bg, h).xml(aspect)}\n</vob>\n</pgc>\n</menus>\n</vmgm>\n</dvdstyler>\n')


if __name__ == "__main__":
    for name, design in DESIGNS.items():
        folder = ROOT / "templates" / design[0]
        folder.mkdir(exist_ok=True)
        for wide in (True, False):
            (folder / f"{name}{'WS' if wide else ''}.dvdt").write_text(template(name, wide), encoding="utf-8")
    print(len(DESIGNS), "templates")
