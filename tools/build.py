#!/usr/bin/env python3
"""Builds the profile README images (assets/light and assets/dark).

Text is converted to outlines because GitHub shows these SVGs through <img>,
where web fonts cannot load. Needs: pip install fonttools uharfbuzz, and the
Google Sans Flex variable font (OFL), from
https://github.com/google/fonts/tree/main/ofl/googlesansflex

    python tools/build.py /path/to/GoogleSansFlex.ttf [preview-dir]

To change a project, a chip or a colour, edit the data below and run it again.
"""
import io
import json
import math
import os
import sys

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Extra decoration: chip logos, styled headings, banner sparkles, card shapes and arrows.
# On by default; run with POLISH=0 to build without it.
POLISH = os.environ.get("POLISH") != "0"
USER = "likhsout"

# ───────────────────────────── content ─────────────────────────────

NAME = ["Raisul Islam", "Likhon"]
PLACE = "Dhaka, Bangladesh"
TAGLINE = "I build Android apps, Flutter tools and automation that stay out of your way."

TOOLKIT = [
    ("Languages", ["Python", "Dart", "Kotlin", "TypeScript", "JavaScript"]),
    ("Apps and UI", ["Flutter", "Jetpack Compose", "React", "Tailwind CSS"]),
    ("Tools", ["Node.js", "SQLite", "Linux", "GitHub Actions", "Git", "Bash"]),
]

# file, eyebrow, title, description, tags, icon, link, colour role, button label
FEATURED = [
    # The source repo (NeoTechDev/DIU-Campus-Schedule-android) is private, so this links to Google Play.
    ("feature-campus", "Flagship", "DIU Campus Schedule",
     "A campus assistant app for Daffodil International University: class schedules, exams, tasks and notes.",
     ["Kotlin", "Jetpack Compose", "Firebase"], "calendar",
     "https://play.google.com/store/apps/details?id=com.om.diucampusschedule", "primary", "Get it on Google Play"),
    ("feature-photonest", "Now building", "Google Photonest",
     "Unofficial Morphe-compatible patch bundle for the Google Photos Android app.",
     ["Java", "Morphe"], "image", f"https://github.com/{USER}/google-photonest", "plum", "View repository"),
]

# file, title, description, tags, icon, repo
CARDS = [
    ("card-resonance", "Resonance",
     "Fully offline local music player for Android, designed in Material 3 Expressive.",
     "Flutter · Dart", "music", "resonance"),
    ("card-rvx", "Likhsout RVX Patches",
     "Morphe-compatible YouTube and YouTube Music patches with MicroG support.",
     "Java · Kotlin", "layers", "likhsout-rvx-patches"),
    ("card-watcher", "Watcher",
     "Personal movie and series tracker with cloud backup.",
     "Flutter · Dart", "film", "watcher"),
    ("card-cashbook", "CashBook",
     "Offline-first personal finance manager and debt ledger.",
     "Flutter · SQLite", "wallet", "cashbook"),
    ("card-2fa", "Buffer Authenticator",
     "Offline, zero-knowledge 2FA codes encrypted locally with WebCrypto.",
     "TypeScript · WebCrypto", "shield", "buffer-authenticator"),
    # A public fork of aanneion/feather_browser, so the repo page credits the original.
    ("card-feather", "Feather Browser",
     "An under-2 MB privacy-first Android browser with isolated profiles and ad blocking.",
     "Built with aanneion · Kotlin", "feather", "feather_browser"),
    ("card-retailsync", "RetailSync",
     "Centralized super-shop warehouse management for modern trade.",
     "Web app", "box", "https://retailsync-two.vercel.app"),  # the repo is private, so this links to the live site
    ("card-tblock", "T-Block Origin",
     "Fast Manifest V3 content blocker with Material Design 3.",
     "JavaScript · MV3", "block", "T-Block-Origin"),
    ("card-portfolio-maker", "Portfolio Maker",
     "Makes a portfolio website and a matching GitHub README from one content file.",
     "Python · HTML · SVG", "site", "Portfolio-Maker"),
]

# file, label, icon, style, link
BUTTONS = [
    ("btn-email", "Email me", "mail", "filled", "mailto:raisulislamlikhon12@gmail.com"),
    ("btn-portfolio", "Portfolio", "site", "tonal", "https://likhsout.github.io"),
    ("btn-instagram", "Instagram", "camera", "filled", "https://www.instagram.com/likhsout"),
    ("btn-follow", "Follow on GitHub", "follow", "tonal", f"https://github.com/{USER}?tab=followers"),
]

# ───────────────────────────── colours ─────────────────────────────

LIGHT = dict(
    hero_bg="#FFDADB", hero_fg="#40000C", hero_sub="#5C1A24", hero_shape="#A8243B", hero_mark="#FFFFFF",
    hero_pill="#FFC94D", hero_blob="#5B2A4E", tag_bg="#A8243B", tag_fg="#FFFFFF",
    label="#6B5557", chip_bg="#FFFFFF", chip_fg="#22191A", chip_line="#D8C2C3", chip_logo="#A8243B",
    primary=dict(bg="#A8243B", deco="#B4314A", fg="#FFFFFF", sub="#FFDADB", shape="#FFC94D", icon="#4A1320",
                 btn_bg="#FFFFFF", btn_fg="#8C1D2F", chip_bg="#8C1D2F", chip_fg="#FFFFFF"),
    plum=dict(bg="#5B2A4E", deco="#69365C", fg="#FFFFFF", sub="#F6D9EC", shape="#FFB3B6", icon="#4A1320",
              btn_bg="#FFFFFF", btn_fg="#5B2A4E", chip_bg="#47203D", chip_fg="#FFFFFF"),
    rose=dict(bg="#FFE9E8", fg="#22191A", sub="#534345", ibg="#A8243B", ifg="#FFFFFF", deco="#FFD9D8"),
    amber=dict(bg="#FFF1CC", fg="#241A00", sub="#4F4530", ibg="#5B2A4E", ifg="#FFFFFF", deco="#FFE6A6"),
    head_fg="#22191A", head_mark="#A8243B",
    filled=("#A8243B", "#FFFFFF", None), tonal=("#FFDADB", "#40000C", None), outlined=("none", "#22191A", "#857374"),
)
DARK = dict(
    hero_bg="#5C1A24", hero_fg="#FFFFFF", hero_sub="#FFDADB", hero_shape="#FFB3B6", hero_mark="#680018",
    hero_pill="#FFC94D", hero_blob="#E7B4DA", tag_bg="#FFB3B6", tag_fg="#680018",
    label="#D8C2C3", chip_bg="#2B2122", chip_fg="#F1DEDF", chip_line="#5E4B4D", chip_logo="#FFB3B6",
    primary=dict(bg="#8C1D2F", deco="#9A2A3D", fg="#FFFFFF", sub="#FFDADB", shape="#FFC94D", icon="#4A1320",
                 btn_bg="#FFDADB", btn_fg="#680018", chip_bg="#6E1525", chip_fg="#FFFFFF"),
    plum=dict(bg="#4A2440", deco="#58304D", fg="#FFFFFF", sub="#F6D9EC", shape="#FFB3B6", icon="#4A1320",
              btn_bg="#F6D9EC", btn_fg="#3A1730", chip_bg="#3A1B32", chip_fg="#FFFFFF"),
    rose=dict(bg="#2E2223", fg="#F1DEDF", sub="#D8C2C3", ibg="#FFB3B6", ifg="#680018", deco="#3A2B2C"),
    amber=dict(bg="#2C2618", fg="#F3E6C8", sub="#D6C7A8", ibg="#FFC94D", ifg="#3D2E00", deco="#3A3220"),
    head_fg="#F1DEDF", head_mark="#FFB3B6",
    filled=("#FFB3B6", "#680018", None), tonal=("#5C1A24", "#FFDADB", None), outlined=("none", "#F1DEDF", "#A08C8D"),
)

# ───────────────────────────── text as outlines ─────────────────────────────


class Face:
    """One static weight of the font: shapes text and returns its outline."""

    def __init__(self, font_path, wght, opsz):
        var = TTFont(font_path)
        inst = instancer.instantiateVariableFont(var, {"wght": wght, "opsz": opsz, "wdth": 100, "ROND": 0, "slnt": 0})
        buf = io.BytesIO()
        inst.save(buf)
        data = buf.getvalue()
        self.tt = TTFont(io.BytesIO(data))
        self.glyphs = self.tt.getGlyphSet()
        self.upm = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(data))

    def _shape(self, s):
        b = hb.Buffer()
        b.add_str(s)
        b.guess_segment_properties()
        hb.shape(self.hb, b)
        return [(self.tt.getGlyphName(i.codepoint), p.x_advance, p.x_offset, p.y_offset)
                for i, p in zip(b.glyph_infos, b.glyph_positions)]

    def width(self, s, size, track=0.0):
        g = self._shape(s)
        return (sum(a for _, a, _, _ in g) / self.upm + track * len(g)) * size

    def outline(self, s, track=0.0):
        pen = SVGPathPen(self.glyphs, ntos=lambda v: str(int(round(v))))
        x = 0
        for name, adv, xo, yo in self._shape(s):
            self.glyphs[name].draw(TransformPen(pen, (1, 0, 0, 1, x + xo, yo)))
            x += adv + track * self.upm
        return pen.getCommands()


FACES = {}


def text(s, x, y, size, face, fill, anchor="start", track=0.0):
    """Outlined text with its baseline at y. anchor: start, middle or end."""
    f = FACES[face]
    w = f.width(s, size, track)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    k = size / f.upm
    return f'<path fill="{fill}" transform="translate({x:.2f} {y:.2f}) scale({k:.5f} {-k:.5f})" d="{f.outline(s, track)}"/>'


def _greedy(s, size, face, max_w):
    f, lines, cur = FACES[face], [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if cur and f.width(trial, size) > max_w:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def wrap(s, size, face, max_w):
    """Wraps to max_w, then narrows the box while the line count holds, so no line ends on a lone word."""
    best = _greedy(s, size, face, max_w)
    w = max_w
    while len(best) > 1 and w > max_w * 0.55:
        w -= 6
        trial = _greedy(s, size, face, w)
        if len(trial) != len(best):
            break
        best = trial
    return best


# ───────────────────────────── shapes ─────────────────────────────

MOTION = """<style>
@media (prefers-reduced-motion:no-preference){
.spin{animation:spin 24s linear infinite}
.float{animation:float 5s ease-in-out infinite}
.pop{animation:pop 3.2s cubic-bezier(.34,1.56,.64,1) infinite}
.morph{animation:morph 7s ease-in-out infinite}
.twinkle{animation:twinkle 2.8s ease-in-out infinite}
.slow{animation:spin 60s linear infinite}
}
@keyframes twinkle{0%,100%{transform:scale(1) rotate(0)}50%{transform:scale(.55) rotate(45deg)}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes float{50%{transform:translateY(-14px)}}
@keyframes pop{50%{transform:scale(1.12)}}
@keyframes morph{0%,100%{rx:42px;transform:rotate(0)}33%{rx:22px;transform:rotate(60deg)}66%{rx:32px;transform:rotate(120deg)}}
</style>"""


def cookie(cx, cy, size, color, n=12, cls="spin"):
    """The Material 3 scalloped circle, spinning around its own centre."""
    r, sw = 40, 16
    dash = 2 * 3.14159265 * r / n
    k = size / 124
    return (f'<g transform="translate({cx} {cy})"><g class="{cls}"><g transform="scale({k:.4f})">'
            f'<circle r="{r}" fill="{color}"/><circle r="{r}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-dasharray="0 {dash:.3f}" stroke-linecap="round"/></g></g></g>')


ICONS = {
    "music": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "feather": '<path d="M20.200 3.800a5.500 5.500 0 00-7.800 0L5 11.200V19h7.800l7.400-7.400a5.500 5.500 0 000-7.800zM16 8L3 21M17 15H9"/>',
    "table": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 10h18M3 15h18M9 4v16"/>',
    "image": '<rect x="3" y="5" width="18" height="14" rx="3"/><circle cx="9" cy="10" r="1.5"/><path d="M21 16l-5-5-8 8"/>',
    "layers": '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    "film": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M8 4v16M16 4v16M3 9h5M3 15h5M16 9h5M16 15h5"/>',
    "wallet": '<path d="M3 8V7a3 3 0 013-3h11v4"/><rect x="3" y="8" width="18" height="12" rx="3"/><circle cx="16.5" cy="14" r="1.2"/>',
    "shield": '<path d="M12 3l8 3v6c0 4.500-3.200 8-8 9-4.800-1-8-4.500-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.500 3 14.500 0 18M12 3c-3 3.500-3 14.500 0 18"/>',
    "box": '<path d="M12 3l8 4.500v9L12 21l-8-4.500v-9z"/><path d="M4 7.500l8 4.500 8-4.500M12 12v9"/>',
    "block": '<circle cx="12" cy="12" r="9"/><path d="M5.600 5.600l12.800 12.800"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M4 7l8 6 8-6"/>',
    "site": '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M3 9h18"/>',
    "camera": '<rect x="3" y="6" width="18" height="14" rx="4"/><circle cx="12" cy="13" r="3.500"/><path d="M8 6l1.500-2h5L16 6"/>',
    "follow": '<circle cx="10" cy="8" r="4"/><path d="M3 20c0-3.500 3-6 7-6s7 2.500 7 6M19 7v6M16 10h6"/>',
    "arrow": '<path d="M7 17L17 7M9 7h8v8"/>',
}


def icon(name, x, y, size, color, width=2.0):
    """A stroke icon with its top-left corner at x, y."""
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({size / 24:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


# Logos for the toolkit chips: 24 x 24 paths from Simple Icons (CC0), keyed by chip label.
with open(os.path.join(REPO, "tools", "brand-icons.json"), encoding="utf-8") as _fh:
    BRAND = json.load(_fh)


def chip(label, x, y, bg, fg, line=None, size=15, h=36, pad=18, logo=None):
    """A chip. logo is a colour: when given and the label has a logo, it is drawn before the text."""
    mark = 16 if logo and label in BRAND else 0
    lead = pad - 4 if mark else pad
    w = lead + (mark + 8 if mark else 0) + FACES["semi"].width(label, size) + pad
    stroke = f' stroke="{line}" stroke-width="1.5"' if line else ""
    inset = 0.75 if line else 0
    o = f'<rect x="{x + inset:.2f}" y="{y + inset}" width="{w - 2 * inset:.2f}" height="{h - 2 * inset}" rx="12" fill="{bg}"{stroke}/>'
    if mark:
        o += (f'<path fill="{logo}" transform="translate({x + lead:.2f} {y + (h - mark) / 2}) scale({mark / 24:.4f})" '
              f'd="{BRAND[label]}"/>')
    return o + text(label, x + lead + (mark + 8 if mark else 0), y + h / 2 + size * 0.36, size, "semi", fg), w


def svg(w, h, title, body, motion=True):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}" role="img" '
            f'aria-label="{title}"><title>{title}</title>{MOTION if motion else ""}{body}</svg>\n')


# ───────────────────────────── the images ─────────────────────────────


# One 16 second loop: look around, tilt, wiggle the antennae, hop, with a blink between each.
ANDROID_MOTION = """<style>
.eye{transform-box:fill-box;transform-origin:center}.al{transform-origin:-33px -19px}.ar{transform-origin:33px -19px}.hd{transform-origin:0 34px}
@media (prefers-reduced-motion:no-preference){
.eye{animation:blink 16s linear infinite}.eyes{animation:look 16s ease-in-out infinite}.hd{animation:head 16s ease-in-out infinite}
.al{animation:al 16s ease-in-out infinite}.ar{animation:ar 16s ease-in-out infinite}
}
@keyframes blink{0%,1.5%,3.5%,12%,14%,24%,26%,49%,51%,53%,73%,75%,95%,97%,100%{transform:scaleY(1)}2.5%,13%,25%,50%,52%,74%,96%{transform:scaleY(.1)}}
@keyframes look{0%,4%{transform:translateX(0)}7%,12%{transform:translateX(-7px)}15%,20%{transform:translateX(7px)}23%,100%{transform:translateX(0)}}
@keyframes head{0%,27%{transform:none}31%,36%{transform:rotate(-11deg)}41%,46%{transform:rotate(11deg)}50%,77%{transform:none}
79%{transform:scale(1.08,.88)}82%{transform:translateY(-22px) scale(.96,1.05)}85%{transform:scale(1.07,.9)}87%{transform:translateY(-4px)}89%,100%{transform:none}}
@keyframes al{0%,54%{transform:none}56%,60%{transform:rotate(-16deg)}58%,62%{transform:rotate(10deg)}64%{transform:rotate(-5deg)}66%,79%{transform:none}82%{transform:rotate(-9deg)}85%{transform:rotate(12deg)}89%,100%{transform:none}}
@keyframes ar{0%,54%{transform:none}56%,60%{transform:rotate(16deg)}58%,62%{transform:rotate(-10deg)}64%{transform:rotate(5deg)}66%,79%{transform:none}82%{transform:rotate(9deg)}85%{transform:rotate(-12deg)}89%,100%{transform:none}}
</style>"""


def android(color, eye):
    """The Android robot's head, centred on 0, 0: a dome, two antennae and two eyes, each able to move."""
    ant = f'fill="none" stroke="{color}" stroke-width="8" stroke-linecap="round"'
    return (f'{ANDROID_MOTION}<g class="hd"><path class="al" d="M-33-19L-47-43" {ant}/><path class="ar" d="M33-19L47-43" {ant}/>'
            f'<path d="M-62 34A62 62 0 0 1 62 34Z" fill="{color}"/>'
            f'<g class="eyes"><circle class="eye" cx="-27" cy="7" r="6.5" fill="{eye}"/><circle class="eye" cx="27" cy="7" r="6.5" fill="{eye}"/></g></g>')


def _frame(t, n=96):
    """The outline at time t (0 to 1), the same as the portrait frame on the website. Two waves around a circle swell
    and fade, so the shape flows from clover to flower to circle to rounded square and back without stopping."""
    a4 = .085 * math.cos(2 * math.pi * t)
    a8 = .045 * math.sin(4 * math.pi * t)
    pts = []
    for k in range(n):
        th = 2 * math.pi * k / n
        r = 40 * (1 + a4 * math.cos(4 * th) + a8 * math.cos(8 * th))
        pts.append(f"{r * math.sin(th):.1f} {-r * math.cos(th):.1f}")
    return "M" + "L".join(pts) + "Z"


def flow(cx, cy, scale, main, gold, plum, steps=36):
    """The flowing frame: gold and plum layers rock behind the main shape. The <animate> element ignores the reduced
    motion setting, so a still copy of the shape takes its place for people who ask for less movement."""
    frames = [_frame(k / steps) for k in range(steps)]
    morph = f'<animate attributeName="d" dur="20s" repeatCount="indefinite" values="{";".join(frames + frames[:1])}"/>'

    def layers(ref):
        return (f'<g class="rock-b"><use href="#{ref}" transform="scale(1.1)" fill="{plum}"/></g>'
                f'<g class="rock-a"><use href="#{ref}" transform="scale(1.1)" fill="{gold}"/></g><use href="#{ref}" fill="{main}"/>')
    return (f'<style>.still{{display:none}}.rock-a{{transform:rotate(-7deg)}}.rock-b{{opacity:.6;transform:rotate(12deg)}}'
            f'@media (prefers-reduced-motion:reduce){{.moving{{display:none}}.still{{display:inline}}}}'
            f'@media (prefers-reduced-motion:no-preference){{.rock-a{{animation:rock 11s cubic-bezier(.45,0,.55,1) infinite alternate}}'
            f'.rock-b{{animation:rock2 13s cubic-bezier(.45,0,.55,1) infinite alternate}}}}'
            f'@keyframes rock{{from{{transform:rotate(-8deg)}}to{{transform:rotate(8deg)}}}}'
            f'@keyframes rock2{{from{{transform:rotate(14deg)}}to{{transform:rotate(-6deg)}}}}</style>'
            f'<defs><path id="fm" d="{frames[0]}">{morph}</path><path id="fs" d="{frames[0]}"/></defs>'
            f'<g transform="translate({cx} {cy}) scale({scale})"><g class="moving">{layers("fm")}</g><g class="still">{layers("fs")}</g></g>')


def hero(t):
    W, H = 880, 330
    o = ['<defs><clipPath id="c"><rect width="880" height="330" rx="44"/></clipPath></defs><g clip-path="url(#c)">',
         f'<rect width="{W}" height="{H}" fill="{t["hero_bg"]}"/>',
         flow(724, 165, 2.95, t["hero_shape"], t["hero_pill"], t["hero_blob"]),
         f'<g transform="translate(724 164)">{android(t["hero_mark"], t["hero_shape"])}</g>',
         f'<g transform="translate(514 63)"><g class="float"><rect x="-66" y="-29" width="132" height="58" rx="29" fill="{t["hero_pill"]}"/></g></g>',
         f'<g transform="translate(540 262)"><rect class="morph" x="-42" y="-42" width="84" height="84" rx="42" fill="{t["hero_blob"]}"/></g>']
    if POLISH:
        o.append(sparkle(478, 168, 1.25, t["hero_shape"]))
        o.append(sparkle(462, 284, 0.8, t["hero_pill"], delay=1.2))
    pw = FACES["bold"].width(PLACE, 15) + 36
    o.append(f'<rect x="40" y="52" width="{pw:.1f}" height="35" rx="17.5" fill="{t["tag_bg"]}"/>')
    o.append(text(PLACE, 58, 75, 15, "bold", t["tag_fg"]))
    for i, line in enumerate(NAME):
        o.append(text(line, 38, 152 + i * 61, 62, "display", t["hero_fg"], track=-0.02))
    for i, line in enumerate(wrap(TAGLINE, 19, "regular", 460)):
        o.append(text(line, 40, 257 + i * 27, 19, "regular", t["hero_sub"]))
    o.append("</g>")
    return svg(W, H, f"{' '.join(NAME)}, {PLACE}. {TAGLINE}", "".join(o))


def toolkit(t):
    W, x0, gap, row_gap, h = 880, 150, 10, 14, 36
    o, y = [], 0
    for group, items in TOOLKIT:
        o.append(text(group.upper(), 0, y + 23, 13, "bold", t["label"], track=0.08))
        x = x0
        for item in items:
            logo = t["chip_logo"] if POLISH else None
            piece, w = chip(item, x, y, t["chip_bg"], t["chip_fg"], t["chip_line"], logo=logo)
            if x + w > W:
                x, y = x0, y + h + gap
                piece, w = chip(item, x, y, t["chip_bg"], t["chip_fg"], t["chip_line"], logo=logo)
            o.append(piece)
            x += w + gap
        y += h + row_gap
    names = "; ".join(f"{g}: {', '.join(i)}" for g, i in TOOLKIT)
    return svg(W, y - row_gap, f"Toolkit. {names}", "".join(o), motion=False)


def featured(t, eyebrow, title, desc, tags, ic, role, label):
    W, c = 880, t[role]
    lines = wrap(desc, 17, "regular", 640)
    H = 222 + (len(lines) - 1) * 25  # a second line of description makes the card taller
    o = [f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="40"/></clipPath></defs>'
         f'<rect width="{W}" height="{H}" rx="40" fill="{c["bg"]}"/>',
         f'<g clip-path="url(#c)">{cookie(W - 30, 6, 300, c["deco"], cls="slow")}</g>' if POLISH else "",
         cookie(107, H / 2, 150, c["shape"]),
         f'<g transform="translate(107 {H / 2})"><g class="pop">{icon(ic, -28, -28, 56, c["icon"])}</g></g>',
         text(eyebrow.upper(), 206, 50, 14, "bold", c["sub"], track=0.08),
         text(title, 204, 94, 38, "display", c["fg"], track=-0.01)]
    for i, line in enumerate(lines):
        o.append(text(line, 206, 126 + i * 25, 17, "regular", c["sub"]))
    y = 126 + (len(lines) - 1) * 25 + 20
    bw = FACES["bold"].width(label, 16) + 24 + 20 + 10 + 24
    o.append(f'<rect x="206" y="{y}" width="{bw:.1f}" height="46" rx="23" fill="{c["btn_bg"]}"/>')
    o.append(icon("arrow", 230, y + 13, 20, c["btn_fg"], 2.4))
    o.append(text(label, 260, y + 28.8, 16, "bold", c["btn_fg"]))
    x = 206 + bw + 10
    for tag in tags:
        piece, w = chip(tag, x, y + 5, c["chip_bg"], c["chip_fg"])
        o.append(piece)
        x += w + 10
    return svg(W, H, f"{title}. {desc} Built with {', '.join(tags)}.", "".join(o))


def card(t, title, desc, tags, ic, role):
    """A small project card. Three sit in a row, so it is drawn close to the size it is shown at."""
    W, H, c = 288, 252, t[role]
    o = [f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="30"/></clipPath></defs>'
         f'<rect width="{W}" height="{H}" rx="30" fill="{c["bg"]}"/>',
         (f'<g clip-path="url(#c)">{cookie(W - 4, H + 4, 130, c["deco"], cls="slow")}</g>'
          f'<circle cx="{W - 40}" cy="42" r="18" fill="{c["deco"]}"/>' + icon("arrow", W - 49, 33, 18, c["fg"], 2.2)) if POLISH else "",
         cookie(54, 54, 68, c["ibg"]),
         f'<g transform="translate(54 54)"><g class="pop">{icon(ic, -13, -13, 26, c["ifg"])}</g></g>',
         text(title, 22, 122, 21, "bold", c["fg"])]
    lines = wrap(desc, 15, "regular", W - 44)
    assert len(lines) <= 3, f"description too long for a card: {title}"
    assert FACES["bold"].width(title, 21) <= W - 44, f"title too long for a card: {title}"
    for i, line in enumerate(lines):
        o.append(text(line, 22, 149 + i * 21, 15, "regular", c["sub"]))
    o.append(text(tags, 22, H - 22, 13.5, "bold", c["fg"]))
    return svg(W, H, f"{title}. {desc} {tags}.", "".join(o))


def sparkle(cx, cy, k, color, delay=0.0):
    """A four-point Material sparkle that twinkles in place."""
    d = "M0-12C2-3 3-2 12 0 3 2 2 3 0 12-2 3-3 2-12 0-3-2-2-3 0-12Z"
    return (f'<g transform="translate({cx} {cy}) scale({k})"><path class="twinkle" style="animation-delay:{delay}s" '
            f'fill="{color}" d="{d}"/></g>')


def heading(t, title):
    """A section heading in the display face, so headings match the cards."""
    w = 46 + FACES["display"].width(title, 30, -0.01)
    o = cookie(16, 22, 32, t["head_mark"]) + text(title, 42, 33, 30, "display", t["head_fg"], track=-0.01)
    return svg(round(w + 2), 44, title, o)


def button(t, label, ic, style):
    bg, fg, line = t[style]
    h = 56
    w = 30 + 20 + 10 + FACES["bold"].width(label, 18) + 30
    stroke = f' stroke="{line}" stroke-width="2"' if line else ""
    o = [f'<rect x="1" y="1" width="{w - 2:.1f}" height="{h - 2}" rx="27" fill="{bg}"{stroke}/>',
         icon(ic, 30, 18, 20, fg, 2.2),
         text(label, 60, 34.6, 18, "bold", fg)]
    return svg(round(w), h, label, "".join(o), motion=False)


# ───────────────────────────── README ─────────────────────────────


def pic(name, alt, attrs):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/dark/{name}.svg" />'
            f'<img src="./assets/light/{name}.svg" alt="{alt}" {attrs} /></picture>')


def head(title):
    if not POLISH:
        return "## " + title
    return f'<h2>{pic("head-" + title.lower().replace(" ", "-"), title, chr(104) + "eight=" + chr(34) + "36" + chr(34))}</h2>'


def readme():
    repo = lambda r: r if r.startswith("https://") else f"https://github.com/{USER}/{r}"
    out = ["<!-- Images are generated by tools/build.py. Edit the data there, then run it. -->", "",
           pic("hero", f"{' '.join(NAME)}, {PLACE}. {TAGLINE}", 'width="100%"'), "",
           "I'm Likhon, a developer in Dhaka. I build Android apps, Flutter tools, browser extensions and "
           "small automations, and I keep them offline-first and private wherever I can. "
           f"Right now I'm working on [Google Photonest]({repo('google-photonest')}), a patch bundle for the Google Photos Android app.", "",
           head("Toolkit"), "",
           pic("toolkit", "Toolkit: " + "; ".join(f"{g}: {', '.join(i)}" for g, i in TOOLKIT), 'width="100%"'), "",
           head("Projects"), ""]
    for f, _, title, desc, _, _, link, _, _ in FEATURED:
        out += [f'<a href="{link}">{pic(f, f"{title}: {desc}", chr(119) + "idth=" + chr(34) + "100%" + chr(34))}</a>', ""]
    out.append('<p align="center">')
    # A width in pixels gives three in a row on a computer and one per row on a phone.
    for f, title, desc, _, _, r in CARDS:
        out.append(f'  <a href="{repo(r)}">{pic(f, f"{title}: {desc}", chr(119) + "idth=" + chr(34) + "272" + chr(34))}</a>')
    out += ["</p>", "", head("Contributions"), "",
            '<picture><source media="(prefers-color-scheme: dark)" '
            f'srcset="https://raw.githubusercontent.com/{USER}/{USER}/output/snake-dark.svg" />'
            f'<img src="https://raw.githubusercontent.com/{USER}/{USER}/output/snake-light.svg" '
            'alt="Animation of a snake eating my GitHub contribution graph" width="100%" /></picture>', "",
            head("Get in touch"), "", "<p>"]
    for f, label, _, _, href in BUTTONS:
        out.append(f'  <a href="{href}">{pic(f, label, chr(104) + "eight=" + chr(34) + "48" + chr(34))}</a>')
    out += ["</p>", ""]
    return "\n".join(out)


def main():
    font = sys.argv[1]
    for key, wght, opsz in [("regular", 400, 18), ("semi", 600, 18), ("bold", 700, 20), ("display", 800, 48)]:
        FACES[key] = Face(font, wght, opsz)
    for theme, t in (("light", LIGHT), ("dark", DARK)):
        d = os.path.join(REPO, "assets", theme)
        os.makedirs(d, exist_ok=True)
        files = {"hero": hero(t), "toolkit": toolkit(t)}
        for f, eyebrow, title, desc, tags, ic, _, role, label in FEATURED:
            files[f] = featured(t, eyebrow, title, desc, tags, ic, role, label)
        for i, (f, title, desc, tags, ic, _) in enumerate(CARDS):
            files[f] = card(t, title, desc, tags, ic, "amber" if i % 2 else "rose")
        for f, label, ic, style, _ in BUTTONS:
            files[f] = button(t, label, ic, style)
        for title in ("Toolkit", "Projects", "Contributions", "Get in touch") if POLISH else ():
            files["head-" + title.lower().replace(" ", "-")] = heading(t, title)
        for name, data in files.items():
            with open(os.path.join(d, name + ".svg"), "w", encoding="utf-8") as fh:
                fh.write(data)
        print(theme, len(files), "images,", sum(len(v) for v in files.values()) // 1024, "KB")
    md = readme()
    with open(os.path.join(REPO, "README.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    if len(sys.argv) > 2:  # local preview pages, one per theme
        import re
        body = re.sub(r"^## (.+)$", r"<h2>\1</h2>", md, flags=re.M)
        body = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', body)
        body = body.replace("./assets/", "file://" + REPO + "/assets/")
        for theme, bg, fg in (("light", "#ffffff", "#1f2328"), ("dark", "#0d1117", "#f0f6fc")):
            b = body
            if theme == "light":
                b = re.sub(r"<source[^>]+/>", "", b)
            else:
                b = re.sub(r'<source media="[^"]+" srcset="([^"]+)" /><img src="[^"]+"', r'<img src="\1"', b)
            with open(os.path.join(sys.argv[2], f"preview-{theme}.html"), "w", encoding="utf-8") as fh:
                fh.write(f'<body style="margin:0;background:{bg};color:{fg};font:16px/1.5 -apple-system,Segoe UI,sans-serif">'
                         f'<div style="width:846px;margin:0 auto;padding:32px">{b}</div></body>')


if __name__ == "__main__":
    main()
