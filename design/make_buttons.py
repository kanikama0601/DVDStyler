#!/usr/bin/env python3
"""Writes the menu buttons (../buttons/*.xml, buttons.lst) and the photo object.

What a button looks like when it is selected is drawn by the DVD player with a
subpicture: one flat colour per part, on top of the menu. Filling the whole
button would hide its label, so the buttons show the selection with a ring, a
bar or a dot that is invisible otherwise.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NS = 'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'
FONT = "font-family:sans-serif;font-weight:bold"
BUTTONS = {}   # name -> XML


# ------------------------------------------------------------- parameters

def param(title, name, type_, element, attribute=None, hl=None, sel=None):
    a = f"\n\t\t\t<attribute>{attribute}</attribute>" if attribute else ""
    c = ""
    if hl:
        c = ("\n\t\t\t<changeable/>\n\t\t\t<default-value>\n"
             f"\t\t\t\t<highlighted>{hl}</highlighted>\n\t\t\t\t<selected>{sel}</selected>\n\t\t\t</default-value>")
    return (f"\t\t<parameter>\n\t\t\t<title>{title}</title>\n\t\t\t<name>{name}</name>\n\t\t\t<type>{type_}</type>\n"
            f"\t\t\t<element>{element}</element>{a}{c}\n\t\t</parameter>\n")


def highlight(hl="#ff9f1c", sel="#ff5a5f", attribute="stroke", title="Selection colour"):
    return param(title, "highlight", "colour", "highlight", attribute, hl, sel)


LABEL = param("Label", "text", "text", "text") + param("Text colour", "text_fill", "colour", "gText", "fill")
IMAGE = param("Image", "href", "image", "image", "xlink:href")


def colour(title, name, element, attribute="fill"):
    return param(title, name, "colour", element, attribute)


def integer(title, name, element, attribute):
    return param(title, name, "integer", element, attribute)


def write(name, title, svg, params, size, min_size, init=None, kind="button", svg_attrs='width="8" height="8"', attrs=""):
    body = "\n".join("\t\t" + line for line in svg.strip().splitlines())
    i = f"\t<init-parameter>{init}</init-parameter>\n" if init else ""

    def dim(tag, wh):
        return f"\t<{tag}>\n\t\t<width>{wh[0]}</width>\n\t\t<height>{wh[1]}</height>\n\t</{tag}>\n"
    BUTTONS[(kind, name)] = (
        f'<?xml version="1.0" encoding="utf-8"?>\n<!-- written by design/make_buttons.py -->\n<{kind}{attrs}>\n'
        f"\t<title>{title}</title>\n\t<svg {svg_attrs} {NS}>\n{body}\n\t</svg>\n"
        f"\t<parameters>\n{params}\t</parameters>\n{i}{dim('default-size', size)}{dim('min-size', min_size)}</{kind}>\n")


# ----------------------------------------------------------- text buttons

def label(x="50%", y="50%", fill="#ffffff", size=18, anchor="middle", text="button"):
    return (f'<g id="gText" style="fill:{fill};stroke:none">\n'
            f'\t<text id="text" x="{x}" y="{y}" style="{FONT};font-size:{size}" text-anchor="{anchor}" '
            f'dominant-baseline="middle">{text}</text>\n</g>')


def ring(x, y, w, h, rx, width=4):
    return (f'<g id="highlight" style="fill:none;stroke:none">\n'
            f'\t<rect id="ring" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" style="stroke-width:{width}"/>\n</g>')


def box(x, y, w, h, rx, style, id_="body"):
    return f'<rect id="{id_}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" style="{style}"/>'


BLUR = '<defs>\n\t<filter id="blur">\n\t\t<feGaussianBlur stdDeviation="2"/>\n\t</filter>\n</defs>\n'
# body of a wide button, leaves room for the shadow and the ring
B = ("2%", "9%", "96%", "80%")
S = ("2.6%", "14%", "96%", "80%")
RING = ("2%", "9%", "96%", "80%")
TEXT_SIZE = ("140|text+52", "42|text+20")
TEXT_MIN = ("24|text+24", "20|text+8")
ICON_SIZE = ("180|text+76", "42|text+20")
ICON_MIN = ("48|text+48", "20|text+8")
ROUND = integer("Corner round", "rx", "body,ring", "rx")


def play_icon(style):
    """A triangle at the left that keeps its shape whatever size the button has."""
    return (f'<svg x="0" y="0" width="52" height="100%" viewBox="0 0 52 42">\n'
            f'\t<path id="icon" d="M21,13.5 L34,21 L21,28.5 z" style="{style};stroke-width:3;stroke-linejoin:round"/>\n</svg>')


def text_buttons():
    shadow = lambda rx, c="#000000", o=.28: box(*S, rx, f"fill:{c};fill-opacity:{o};stroke:none;filter:url(#blur)", "shadow")
    write("card", "Card",
          BLUR + shadow(9) + "\n" + box(*B, 9, "fill:#ffffff;stroke:#12305a;stroke-width:3") + "\n"
          + play_icon("fill:#12305a;stroke:#12305a") + "\n" + label("46", fill="#12305a", anchor="start") + "\n" + ring(*RING, 9, 5),
          LABEL + colour("Button colour", "fill", "body") + colour("Border colour", "stroke", "body", "stroke")
          + param("Icon colour", "icon_fill", "colour", "icon", "fill") + ROUND + highlight("#007bff", "#ff9f1c"),
          ICON_SIZE, ICON_MIN, "text")
    write("solid", "Rounded",
          BLUR + shadow(9) + "\n" + box(*B, 9, "fill:#2563eb;stroke:none") + "\n" + label() + "\n" + ring(*RING, 9),
          LABEL + colour("Button colour", "fill", "body") + ROUND + highlight(), TEXT_SIZE, TEXT_MIN, "text")
    write("capsule", "Capsule",
          BLUR + shadow(17) + "\n" + box(*B, 17, "fill:#111827;stroke:none") + "\n" + label() + "\n" + ring(*RING, 17),
          LABEL + colour("Button colour", "fill", "body") + ROUND + highlight(), TEXT_SIZE, TEXT_MIN, "text")
    write("gradient", "Gradient",
          BLUR.replace("</defs>", '\t<linearGradient id="grad" x1="0" y1="0" x2="1" y2="0">\n'
                       '\t\t<stop id="stop1" offset="0" stop-color="#7c3aed"/>\n\t\t<stop id="stop2" offset="1" stop-color="#ec4899"/>\n'
                       '\t</linearGradient>\n</defs>')
          + shadow(17) + "\n" + box(*B, 17, "fill:url(#grad);stroke:none") + "\n" + label() + "\n" + ring(*RING, 17),
          LABEL + colour("Left colour", "colour1", "stop1", "stop-color") + colour("Right colour", "colour2", "stop2", "stop-color")
          + ROUND + highlight("#ffffff", "#ffd43b"), TEXT_SIZE, TEXT_MIN, "text")
    write("glass", "Glass",
          box(*B, 10, "fill:#ffffff;fill-opacity:0.2;stroke:#ffffff;stroke-opacity:0.65;stroke-width:1.5") + "\n"
          + label() + "\n" + ring(*RING, 10),
          LABEL + colour("Button colour", "fill", "body") + colour("Border colour", "stroke", "body", "stroke") + ROUND
          + param("Opacity", "opacity", "percent", "body", "fill-opacity") + highlight("#ffffff", "#ffd43b"),
          TEXT_SIZE, TEXT_MIN, "text")
    write("outline", "Outline",
          box(*B, 17, "fill:none;stroke:#ffffff;stroke-width:2") + "\n" + label() + "\n" + ring(*RING, 17),
          LABEL + colour("Border colour", "stroke", "body", "stroke") + ROUND + highlight(), TEXT_SIZE, TEXT_MIN, "text")
    write("double-line", "Double line",
          box(*B, 0, "fill:none;stroke:#d8b46a;stroke-width:1.6") + "\n"
          + box("3.6%", "17%", "92.8%", "64%", 0, "fill:none;stroke:#d8b46a;stroke-width:0.8", "inner") + "\n"
          + label(fill="#f4e3b8") + "\n" + ring(*RING, 0),
          LABEL + colour("Border colour", "stroke", "body,inner", "stroke") + highlight("#ffe08a", "#ffffff"),
          TEXT_SIZE, TEXT_MIN, "text")
    write("underline", "Underline",
          label(y="45%") + '\n<g id="highlight" style="fill:none;stroke:none">\n'
          '\t<rect id="bar" x="5%" y="84%" width="90%" height="10%" rx="2"/>\n</g>',
          LABEL + highlight(attribute="fill"), ("100|text+24", "36|text+14"), ("16|text+12", "16|text+8"), "text",
          attrs=' previewHighlighted="true"')
    write("side-bar", "Side bar",
          label("20", anchor="start") + '\n<g id="highlight" style="fill:none;stroke:none">\n'
          '\t<rect id="bar" x="2" y="12%" width="6" height="76%" rx="3"/>\n</g>',
          LABEL + highlight(attribute="fill"), ("100|text+32", "36|text+12"), ("24|text+24", "16|text+4"), "text",
          attrs=' previewHighlighted="true"')
    write("dot", "Dot",
          label("30", anchor="start") + '\n<circle id="highlight" cx="14" cy="50%" r="6" style="fill:none;stroke:none"/>',
          LABEL + highlight(attribute="fill"), ("100|text+40", "36|text+12"), ("34|text+34", "16|text+4"), "text",
          attrs=' previewHighlighted="true"')
    write("plain-text", "Plain text", label(),
          param("Label", "text", "text", "text")
          + param("Text colour", "text_fill", "colour", "gText", "fill", "#ff9f1c", "#ff5a5f"),
          ("60|text+12", "32|text+10"), ("12|text+6", "12|text+4"), "text", attrs=' previewHighlighted="true"')
    # pop
    write("pop", "Pop",
          box("4%", "18%", "94%", "76%", 11, "fill:#1d1d3b;stroke:#1d1d3b;stroke-width:3", "shadow") + "\n"
          + box("2%", "8%", "94%", "74%", 11, "fill:#ffd23f;stroke:#1d1d3b;stroke-width:3") + "\n"
          + label("49%", "46%", fill="#1d1d3b") + "\n" + ring("2%", "8%", "94%", "74%", 11, 5),
          LABEL + colour("Button colour", "fill", "body") + colour("Border colour", "stroke", "body,shadow", "stroke")
          + colour("Shadow colour", "shadow_fill", "shadow") + integer("Corner round", "rx", "body,ring,shadow", "rx")
          + highlight("#ff3d81", "#ffffff"), ("140|text+52", "46|text+24"), TEXT_MIN, "text")
    write("candy", "Candy",
          box("2%", "18%", "96%", "76%", 18, "fill:#c9346a;stroke:none", "shadow") + "\n"
          + box("2%", "7%", "96%", "76%", 18, "fill:#ff6b9d;stroke:none") + "\n"
          + box("7%", "14%", "86%", "18%", 4, "fill:#ffffff;fill-opacity:0.35;stroke:none", "gloss") + "\n"
          + label(y="47%") + "\n" + ring("2%", "7%", "96%", "87%", 18),
          LABEL + colour("Button colour", "fill", "body") + colour("Shadow colour", "shadow_fill", "shadow")
          + highlight("#fff200", "#ffffff"), ("140|text+56", "46|text+24"), TEXT_MIN, "text")
    write("sticker", "Sticker",
          BLUR + box("2.4%", "13%", "96%", "82%", 19, "fill:#000000;fill-opacity:0.3;stroke:none;filter:url(#blur)", "shadow") + "\n"
          + box("2%", "7%", "96%", "82%", 19, "fill:#ffffff;stroke:none", "border") + "\n"
          + box("4%", "17%", "92%", "62%", 14, "fill:#21b8a6;stroke:none") + "\n" + label(y="48%") + "\n"
          + ring("2%", "7%", "96%", "82%", 19),
          LABEL + colour("Button colour", "fill", "body") + colour("Border colour", "stroke", "border")
          + highlight("#ffb703", "#ff5a5f"), ("140|text+56", "48|text+26"), TEXT_MIN, "text")


# ---------------------------------------------------------- image buttons

EMPTY = "fill:#8893a5;fill-opacity:0.55;stroke:none"


def photo(x, y, w, h, rx):
    """Rounded picture; the grey box shows through as long as there is no picture."""
    clip = ('<defs>\n\t<clipPath id="cp">\n'
            f'\t\t<rect id="clip" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>\n\t</clipPath>\n'
            '\t<filter id="blur">\n\t\t<feGaussianBlur stdDeviation="2.5"/>\n\t</filter>\n</defs>\n')
    img = (box(x, y, w, h, rx, EMPTY, "empty")
           + f'\n<image id="image" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
             'style="clip-path:url(#cp)"/>')
    return clip, img


def image_buttons():
    size, small = ("180", "112"), ("16", "16")
    caption = lambda y, fill, size=17: label(y=y, fill=fill, size=size, text="Text")

    clip, img = photo("4%", "6%", "92%", "86%", 8)
    write("photo", "Photo",
          clip + box("4.6%", "8%", "92%", "87%", 8, "fill:#000000;fill-opacity:0.4;stroke:none;filter:url(#blur)", "shadow") + "\n"
          + img + "\n" + box("4%", "6%", "92%", "86%", 8, "fill:none;stroke:#ffffff;stroke-width:5", "frame") + "\n"
          + ring("4%", "6%", "92%", "86%", 8, 5),
          IMAGE + colour("Border colour", "stroke", "frame", "stroke") + integer("Border width", "stroke-width", "frame,ring", "stroke-width")
          + integer("Corner round", "rx", "clip,empty,frame,ring", "rx") + highlight(), size, small, "href")

    clip, img = photo("4%", "4%", "92%", "73%", 8)
    write("photo-caption", "Photo with caption",
          clip + box("4.6%", "6%", "92%", "74%", 8, "fill:#000000;fill-opacity:0.35;stroke:none;filter:url(#blur)", "shadow") + "\n"
          + img + "\n" + box("4%", "4%", "92%", "73%", 8, "fill:none;stroke:#ffffff;stroke-width:5", "frame") + "\n"
          + caption("91%", "#ffffff") + "\n" + ring("4%", "4%", "92%", "73%", 8, 5),
          IMAGE + colour("Border colour", "stroke", "frame", "stroke") + integer("Border width", "stroke-width", "frame,ring", "stroke-width")
          + integer("Corner round", "rx", "clip,empty,frame,ring", "rx") + LABEL + highlight(), ("180", "134"), small, "href")

    clip, img = photo("7%", "7%", "86%", "69%", 2)
    write("photo-print", "Photo print",
          clip + box("4%", "6%", "94%", "92%", 3, "fill:#000000;fill-opacity:0.4;stroke:none;filter:url(#blur)", "shadow") + "\n"
          + box("3%", "3%", "94%", "92%", 3, "fill:#ffffff;stroke:none", "paper") + "\n" + img + "\n"
          + caption("86%", "#3b3b45") + "\n" + ring("3%", "3%", "94%", "92%", 3, 5),
          IMAGE + colour("Paper colour", "paper", "paper") + LABEL + highlight(), ("180", "134"), small, "href")

    clip, img = photo("3%", "4%", "94%", "91%", 6)
    write("photo-title", "Photo with title bar",
          clip + img + "\n" + box("3%", "70%", "94%", "25%", 6, "fill:#0f172a;fill-opacity:0.78;stroke:none", "bar") + "\n"
          + caption("83%", "#ffffff") + "\n" + ring("3%", "4%", "94%", "91%", 6, 5),
          IMAGE + colour("Bar colour", "bar", "bar") + LABEL + highlight(), ("180", "112"), small, "href")

    clip, img = photo("4%", "5%", "88%", "69%", 10)
    write("photo-pop", "Pop photo",
          clip + box("8%", "11%", "88%", "69%", 10, "fill:#1d1d3b;stroke:none", "shadow") + "\n" + img + "\n"
          + box("4%", "5%", "88%", "69%", 10, "fill:none;stroke:#1d1d3b;stroke-width:4", "frame") + "\n"
          + caption("91%", "#1d1d3b") + "\n" + ring("4%", "5%", "88%", "69%", 10, 5),
          IMAGE + colour("Border colour", "stroke", "frame", "stroke") + colour("Shadow colour", "shadow_fill", "shadow")
          + LABEL + highlight("#ff3d81", "#ffffff"), ("180", "134"), small, "href")

    holes = "\n".join(box(f"{5.5 + i * 11.7:.1f}%", y, "6%", "7%", 1.5, "fill:#f8fafc;fill-opacity:0.9;stroke:none", f"hole{k}{i}")
                      for k, y in enumerate(("6%", "87%")) for i in range(8))
    clip, img = photo("3%", "18%", "94%", "64%", 0)
    write("photo-film", "Film strip",
          clip + box("1.5%", "2%", "97%", "96%", 4, "fill:#16181d;stroke:none", "film") + "\n" + holes + "\n" + img + "\n"
          + ring("1.5%", "2%", "97%", "96%", 4, 5),
          IMAGE + colour("Film colour", "film", "film") + highlight(), ("180", "132"), small, "href")

    write("photo-circle", "Round photo",
          '<defs>\n\t<clipPath id="cp">\n\t\t<circle cx="50%" cy="50%" r="44%"/>\n\t</clipPath>\n</defs>\n'
          f'<circle id="empty" cx="50%" cy="50%" r="44%" style="{EMPTY}"/>\n'
          '<image id="image" x="5%" y="5%" width="90%" height="90%" preserveAspectRatio="xMidYMid slice" style="clip-path:url(#cp)"/>\n'
          '<circle id="frame" cx="50%" cy="50%" r="44%" style="fill:none;stroke:#ffffff;stroke-width:5"/>\n'
          '<g id="highlight" style="fill:none;stroke:none">\n\t<circle id="ring" cx="50%" cy="50%" r="44%" style="stroke-width:5"/>\n</g>',
          IMAGE + colour("Border colour", "stroke", "frame", "stroke") + integer("Border width", "stroke-width", "frame,ring", "stroke-width")
          + highlight(), ("124", "124"), small, "href")

    # the same look for a picture that is no button
    clip, img = photo("3%", "4%", "94%", "90%", 10)
    write("photo", "Photo",
          clip + box("3.6%", "6%", "94%", "91%", 10, "fill:#000000;fill-opacity:0.35;stroke:none;filter:url(#blur)", "shadow") + "\n"
          + img + "\n" + box("3%", "4%", "94%", "90%", 10, "fill:none;stroke:#ffffff;stroke-width:7", "frame"),
          IMAGE + colour("Border colour", "stroke", "frame", "stroke") + integer("Border width", "stroke-width", "frame", "stroke-width")
          + integer("Corner round", "rx", "clip,empty,frame", "rx"), ("288", "180"), small, "href", kind="object")


# ------------------------------------------------------------------ icons

ICONS = {   # drawn in the middle of 0..64; f = filled, s = stroked
    "play": ("Play", "f", "M25,19 L47,32 L25,45 z"),
    "home": ("Home", "f", "M32,15 L49,30 L44,30 L44,47 L36,47 L36,36 L28,36 L28,47 L20,47 L20,30 L15,30 z"),
    "previous": ("Previous", "s", "M37,19 L24,32 L37,45"),
    "next": ("Next", "s", "M27,19 L40,32 L27,45"),
    "up": ("Up", "s", "M19,37 L32,24 L45,37"),
    "down": ("Down", "s", "M19,27 L32,40 L45,27"),
    "back": ("Back arrow", "s", "M27,18 L17,28 L27,38 M17,28 L39,28 C50,28 50,45 39,45 L30,45"),
    "chapters": ("Chapters", "f", "M17,18 L30,18 L30,30 L17,30 z M34,18 L47,18 L47,30 L34,30 z "
                                  "M17,34 L30,34 L30,46 L17,46 z M34,34 L47,34 L47,46 L34,46 z"),
    "music": ("Music", "f", "M27,18 L46,14 L46,39 C46,48 33,48 33,41 C33,36 38,34 42,36 L42,23 L31,25.5 L31,44 "
                            "C31,53 18,53 18,46 C18,41 23,39 27,41 z"),
    "subtitles": ("Subtitles", "s", "M15,18 L49,18 L49,46 L15,46 z M21,33 L29,33 M35,33 L43,33 M21,39.5 L37,39.5"),
    "ok": ("OK", "s", "M19,33 L28,42 L46,23"),
    "cancel": ("Cancel", "s", "M21,21 L43,43 M43,21 L21,43"),
}
SHAPES = {
    "heart": ("Heart", "M32,56 C-2,34 8,8 23,8 C28,8 31,12 32,15 C33,12 36,8 41,8 C56,8 66,34 32,56 z", "#ff4d7e", "#ffffff"),
    "star": ("Star", "M32,5 L40.2,22.7 L59.6,25 L45.3,38.3 L49,57.5 L32,48 L15,57.5 L18.7,38.3 L4.4,25 L23.8,22.7 z", "#ffc400", "#7a4b00"),
}


def icons():
    def glyph(mode, d, c):
        return (f'<path id="icon" d="{d}" style="fill:{c if mode == "f" else "none"};stroke:{c};'
                f'stroke-width:{2 if mode == "f" else 5.5};stroke-linejoin:round;stroke-linecap:round"/>')
    dims, small = ("48", "48"), ("8", "8")
    for name, (title, mode, d) in ICONS.items():
        ip = param("Icon colour", "icon_stroke", "colour", "icon", "stroke")
        if mode == "f":
            ip += param("Icon colour", "icon_fill", "colour", "icon", "fill")
        write(f"icon-{name}", title,
              '<circle id="body" cx="32" cy="32" r="27" style="fill:#2563eb;stroke:none"/>\n' + glyph(mode, d, "#ffffff")
              + '\n<circle id="highlight" cx="32" cy="32" r="27" style="fill:none;stroke:none;stroke-width:6"/>',
              colour("Button colour", "fill", "body") + ip + highlight(), dims, small,
              svg_attrs='width="48" height="48" viewBox="0 0 64 64"')
    for name, (title, d, c, ic) in SHAPES.items():
        write(f"shape-{name}", title,
              f'<path id="body" d="{d}" style="fill:{c};stroke:{c};stroke-width:4;stroke-linejoin:round"/>\n'
              f'<path id="icon" d="M26,21 L44,32 L26,43 z" style="fill:{ic};stroke:{ic};stroke-width:3;stroke-linejoin:round"/>\n'
              f'<path id="highlight" d="{d}" style="fill:none;stroke:none;stroke-width:5;stroke-linejoin:round"/>',
              colour("Button colour", "fill", "body") + colour("Icon colour", "icon_fill", "icon") + highlight("#ffffff", "#2563eb"),
              ("64", "64"), small, svg_attrs='width="64" height="64" viewBox="0 0 64 64"')


text_buttons()
image_buttons()
icons()

if __name__ == "__main__":
    for (kind, name), xml in BUTTONS.items():
        (ROOT / f"{kind}s" / f"{name}.xml").write_text(xml, encoding="utf-8")
    names = [n for k, n in BUTTONS if k == "button"]
    (ROOT / "buttons" / "buttons.lst").write_text("".join(f"{n}.xml\n" for n in names))
    print(len(names), "buttons")
