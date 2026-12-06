"""Anki City building art: writes each building as SVG and renders it to PNG.

Dev-only: this folder is not part of the add-on. Users only get the PNGs.
Needs: pip install resvg-py pillow

Make the PNGs the add-on ships (transparent background):
    python art/buildings.py anki_city/images
Make preview pictures to look at (background, tile, contact sheets, SVGs):
    python art/buildings.py some/other/folder --preview

Every PNG is 360x600 (4x game size) with the tile centre at (180, 500),
which city_window.py relies on to line the art up with the grid.
"""
import random
import sys
from pathlib import Path

import resvg_py

CANVAS_W, CANVAS_H = 360, 600
CX, CY = 180, 500          # centre of the ground tile; every building is anchored here
TW, TH = 160, 80           # half tile, 4x the in-game 80x40 tile


def lerp_hex(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


class Art:
    def __init__(self, name, broken, preview):
        self.name = name
        self.broken = broken
        self.preview = preview
        self.k = 0.55 if broken else 1.0     # broken buildings are squashed
        self.rng = random.Random(name)
        self.defs = []
        self.body = []
        self.grads = {}

    # ---------- helpers ----------
    def Z(self, z):
        return z * self.k

    def grad(self, top, bottom):
        key = (top, bottom)
        if key not in self.grads:
            gid = f"g{len(self.grads)}"
            self.grads[key] = gid
            self.defs.append(
                f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/>'
                f'</linearGradient>')
        return f"url(#{self.grads[key]})"

    def glow(self, big=False):
        return ' filter="url(#glowbig)"' if big else ' filter="url(#glow)"'

    def add(self, s):
        self.body.append(s)

    # ---------- shapes ----------
    def box(self, w, z0, z1, pal, windows=None, ox=0, oy=0, edge=True):
        """An isometric box: footprint half-width w (depth is w/2), from height z0 to z1."""
        cx, cy = CX + ox, CY + oy
        h = w / 2
        z0, z1 = self.Z(z0), self.Z(z1)
        left = f"{cx-w},{cy-z0} {cx},{cy+h-z0} {cx},{cy+h-z1} {cx-w},{cy-z1}"
        right = f"{cx+w},{cy-z0} {cx},{cy+h-z0} {cx},{cy+h-z1} {cx+w},{cy-z1}"
        top = f"{cx},{cy-h-z1} {cx+w},{cy-z1} {cx},{cy+h-z1} {cx-w},{cy-z1}"
        if self.broken:
            lf, rf, tf = self.grad("#2b2b33", "#17171c"), self.grad("#34343d", "#1f1f25"), "#3a3a44"
        else:
            lf = self.grad(lerp_hex(pal["face"], "#000000", 0.25), lerp_hex(pal["face"], "#000000", 0.75))
            rf = self.grad(pal["face"], lerp_hex(pal["face"], "#000000", 0.6))
            tf = pal.get("roof", lerp_hex(pal["face"], "#ffffff", 0.15))
        self.add(f'<polygon points="{left}" fill="{lf}"/>')
        self.add(f'<polygon points="{right}" fill="{rf}"/>')
        self.add(f'<polygon points="{top}" fill="{tf}"/>')
        if windows:
            self.face_windows(cx, cy, w, z0, z1, windows)
        if self.broken:
            self.cracks(cx, cy, w, z0, z1)
        if edge:
            colour = "#5c5c68" if self.broken else pal["edge"]
            g = "" if self.broken else self.glow()
            for pts in (left, right, top):
                self.add(f'<polygon points="{pts}" fill="none" stroke="{colour}" stroke-width="3" '
                         f'stroke-linejoin="round"{g}/>')
        return cx, cy - z1, w   # roof centre and width, for things placed on top

    def left_face(self, cx, cy, w, z0):
        return f"matrix(1,0.5,0,-1,{cx-w},{cy-z0})"

    def right_face(self, cx, cy, w, z0):
        return f"matrix(1,-0.5,0,-1,{cx},{cy+w/2-z0})"

    def roof_face(self, cx, roof_y, w):
        return f"matrix(1,-0.5,1,0.5,{cx-w},{roof_y})"

    def face_windows(self, cx, cy, w, z0, z1, spec):
        height = z1 - z0
        for side, m in (("L", self.left_face(cx, cy, w, z0)), ("R", self.right_face(cx, cy, w, z0))):
            self.add(f'<g transform="{m}">')
            kind = spec["kind"]
            colours = spec["colours"]
            if kind == "grid":
                cols, ww, wh, gap = spec["cols"], spec.get("w", 14), spec.get("h", 11), spec.get("gap", 24)
                step = w / cols
                for v in range(int(spec.get("bottom", 18)), int(height - spec.get("top", 18)), gap):
                    for i in range(cols):
                        u = step * i + (step - ww) / 2
                        self.window(u, v, ww, wh, colours, spec.get("dark", 0.25))
            elif kind == "bands":
                gap, bh = spec.get("gap", 30), spec.get("h", 8)
                for v in range(int(spec.get("bottom", 16)), int(height - 14), gap):
                    self.window(8, v, w - 16, bh, colours, spec.get("dark", 0.15))
            elif kind == "vstrips":
                n, sw = spec.get("n", 3), spec.get("w", 8)
                step = w / n
                for i in range(n):
                    u = step * i + (step - sw) / 2
                    self.window(u, 14, sw, max(height - 28, 4), colours, spec.get("dark", 0.0))
            self.add("</g>")

    def window(self, u, v, ww, wh, colours, dark):
        if self.broken:
            r = self.rng.random()
            colour = "#5e1c1c" if r < 0.18 else ("#8a5a1a" if r < 0.22 else "#24242c")
            self.add(f'<rect x="{u:.1f}" y="{v:.1f}" width="{ww:.1f}" height="{wh:.1f}" fill="{colour}"/>')
            return
        if self.rng.random() < dark:
            self.add(f'<rect x="{u:.1f}" y="{v:.1f}" width="{ww:.1f}" height="{wh:.1f}" fill="#141a2a"/>')
            return
        colour = self.rng.choice(colours)
        self.add(f'<rect x="{u:.1f}" y="{v:.1f}" width="{ww:.1f}" height="{wh:.1f}" fill="{colour}"{self.glow()}/>')

    def cracks(self, cx, cy, w, z0, z1):
        height = z1 - z0
        if height < 40:
            return
        for m in (self.left_face(cx, cy, w, z0), self.right_face(cx, cy, w, z0)):
            u = self.rng.uniform(w * 0.2, w * 0.7)
            v = height - 6
            pts = []
            while v > height * 0.25:
                pts.append(f"{u:.1f},{v:.1f}")
                u += self.rng.uniform(-14, 14)
                v -= self.rng.uniform(14, 26)
            self.add(f'<g transform="{m}"><polyline points="{" ".join(pts)}" fill="none" '
                     f'stroke="#050507" stroke-width="4" stroke-linejoin="round"/></g>')

    def antenna(self, x, base_y, length, tip, width=4):
        if self.broken:
            self.add(f'<line x1="{x}" y1="{base_y}" x2="{x+12}" y2="{base_y-18}" stroke="#5c5c68" stroke-width="{width+1}"/>')
            return
        self.add(f'<line x1="{x}" y1="{base_y}" x2="{x}" y2="{base_y-length}" stroke="#9a9ab4" stroke-width="{width}"/>')
        self.add(f'<circle cx="{x}" cy="{base_y-length}" r="6" fill="{tip}"{self.glow()}/>')

    def roof_ring(self, cx, roof_y, w, colour, inset=0.25):
        if self.broken:
            return
        a = w * inset
        b = w - a
        self.add(f'<g transform="{self.roof_face(cx, roof_y, w)}"><rect x="{a}" y="{a}" width="{b-a}" height="{b-a}" '
                 f'fill="none" stroke="{colour}" stroke-width="3"{self.glow()}/></g>')

    def face_sign(self, cx, cy, w, z0, side, u, v, sw, sh, colour, fill_opacity=1.0):
        if self.broken:
            return
        m = self.left_face(cx, cy, w, self.Z(z0)) if side == "L" else self.right_face(cx, cy, w, self.Z(z0))
        self.add(f'<g transform="{m}"><rect x="{u}" y="{v}" width="{sw}" height="{sh}" fill="{colour}" '
                 f'fill-opacity="{fill_opacity}"{self.glow()}/></g>')

    # ---------- output ----------
    def svg(self):
        bg = ""
        if self.preview:
            bg = (f'<rect width="{CANVAS_W}" height="{CANVAS_H}" fill="#05060d"/>'
                  f'<polygon points="{CX},{CY-TH} {CX+TW},{CY} {CX},{CY+TH} {CX-TW},{CY}" '
                  f'fill="#0b1020" stroke="#00c8ff" stroke-width="3"/>')
        filters = (
            f'<filter id="glow" filterUnits="userSpaceOnUse" x="-50" y="-50" width="{CANVAS_W+100}" height="{CANVAS_H+100}">'
            '<feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/>'
            '<feMergeNode in="SourceGraphic"/></feMerge></filter>'
            f'<filter id="glowbig" filterUnits="userSpaceOnUse" x="-50" y="-50" width="{CANVAS_W+100}" height="{CANVAS_H+100}">'
            '<feGaussianBlur stdDeviation="10" result="b"/><feMerge><feMergeNode in="b"/>'
            '<feMergeNode in="SourceGraphic"/></feMerge></filter>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{CANVAS_W}" height="{CANVAS_H}" '
                f'viewBox="0 0 {CANVAS_W} {CANVAS_H}"><defs>{filters}{"".join(self.defs)}</defs>'
                f'{bg}{"".join(self.body)}</svg>')


# =====================================================================
# The 10 buildings
# =====================================================================

def nexus_tower(a):
    pal = {"face": "#3b2a66", "edge": "#ff2bd6"}
    cx, ry, w = a.box(96, 0, 300, pal, {"kind": "grid", "cols": 3, "colours": ["#ffd23c", "#ffe68a"]})
    a.face_sign(CX, CY, 96, 0, "R", 84, a.Z(110), 6, a.Z(150), "#00f0ff")
    a.roof_ring(cx, ry, w, "#ff2bd6")
    a.antenna(cx, ry, 70, "#ff3b3b")


def neon_spire(a):
    pal = {"face": "#13325a", "edge": "#00e5ff"}
    win = {"kind": "bands", "colours": ["#bff6ff", "#7fe8ff"], "gap": 24, "h": 6}
    a.box(104, 0, 150, pal, win)
    a.box(78, 150, 260, pal, win)
    cx, ry, w = a.box(52, 260, 340, pal, win)
    if not a.broken:
        apex = ry - 110
        h = w / 2
        a.add(f'<polygon points="{cx-w},{ry} {cx},{ry+h} {cx},{apex}" fill="{a.grad("#1e4a80", "#0a1a33")}"/>')
        a.add(f'<polygon points="{cx+w},{ry} {cx},{ry+h} {cx},{apex}" fill="{a.grad("#2a62a8", "#0f2647")}"/>')
        a.add(f'<polyline points="{cx-w},{ry} {cx},{apex} {cx+w},{ry}" fill="none" stroke="#ff4fd8" '
              f'stroke-width="3"{a.glow()}/>')
        a.add(f'<line x1="{cx}" y1="{ry+h}" x2="{cx}" y2="{apex}" stroke="#ff4fd8" stroke-width="3"{a.glow()}/>')
        a.add(f'<circle cx="{cx}" cy="{apex}" r="7" fill="#ffffff"{a.glow(True)}/>')
    else:
        a.antenna(cx, ry, 0, "")


def chrome_citadel(a):
    pal = {"face": "#5b6478", "edge": "#00ff8c", "roof": "#7a849a"}
    win = {"kind": "vstrips", "colours": ["#00ff8c", "#9dffcf"], "n": 4, "w": 7}
    a.box(128, 0, 120, pal, win)
    # four corner turrets
    for ox, oy in ((-84, 0), (84, 0), (0, -42), (0, 42)):
        if (ox, oy) == (0, 42):
            continue  # front turret would hide the core; leave it off
        a.box(24, 120, 175, pal, None, ox=ox, oy=oy)
    cx, ry, w = a.box(58, 120, 215, pal, {"kind": "grid", "cols": 2, "colours": ["#00ff8c"], "gap": 22})
    a.box(24, 120, 165, pal, None, ox=0, oy=42)
    a.roof_ring(cx, ry, w, "#c8ff00", 0.2)
    a.antenna(cx, ry, 45, "#c8ff00")


def pulse_arcade(a):
    pal = {"face": "#3a1240", "edge": "#ff8a00"}
    cx, ry, w = a.box(124, 0, 95, pal, {"kind": "grid", "cols": 5, "colours": ["#ff4fa3", "#ffb347"], "gap": 26, "w": 12})
    if a.broken:
        return
    # marquee light dots along the bottom of both faces
    for m in (a.left_face(CX, CY, 124, 0), a.right_face(CX, CY, 124, 0)):
        dots = "".join(f'<circle cx="{u}" cy="8" r="3" fill="#ffe14d"/>' for u in range(8, 124, 12))
        a.add(f'<g transform="{m}"{a.glow()}>{dots}</g>')
    # big billboard standing on the roof, facing the right side
    bw, bh = 110, 90
    m = f"matrix(1,-0.5,0,-1,{cx-50},{ry+20})"
    a.add(f'<g transform="{m}"><rect x="0" y="0" width="{bw}" height="{bh}" fill="#12051a" '
          f'stroke="#ff2b8a" stroke-width="4"{a.glow()}/>'
          f'<polyline points="14,45 34,45 44,70 58,20 70,58 78,45 98,45" fill="none" stroke="#ff8a00" '
          f'stroke-width="5" stroke-linejoin="round"{a.glow(True)}/></g>')
    # billboard legs
    a.add(f'<line x1="{cx-30}" y1="{ry+10}" x2="{cx-30}" y2="{ry-2}" stroke="#555" stroke-width="4"/>')


def data_vault(a):
    pal = {"face": "#0f2a3a", "edge": "#2f7bff", "roof": "#14394f"}
    cx, ry, w = a.box(108, 0, 165, pal, None)
    if a.broken:
        return
    # glowing horizontal data bands and circuit traces on both faces
    for m in (a.left_face(CX, CY, 108, 0), a.right_face(CX, CY, 108, 0)):
        bands = "".join(f'<rect x="0" y="{v}" width="108" height="5" fill="#00e5c7"/>' for v in (40, 85, 130))
        trace = ('<polyline points="20,0 20,25 45,25 45,60 80,60 80,100 60,100 60,150" fill="none" '
                 'stroke="#2f7bff" stroke-width="3"/>'
                 '<circle cx="60" cy="150" r="5" fill="#2f7bff"/>')
        a.add(f'<g transform="{m}"{a.glow()}>{bands}{trace}</g>')
    # roof vents
    vents = "".join(f'<rect x="{x}" y="{y}" width="18" height="18" fill="#0a1d2a" stroke="#00e5c7" stroke-width="2"/>'
                    for x in (22, 62) for y in (22, 62))
    a.add(f'<g transform="{a.roof_face(cx, ry, w)}"{a.glow()}>{vents}</g>')


def holo_plaza(a):
    pal = {"face": "#2b1850", "edge": "#b26bff"}
    cx, ry, w = a.box(112, 0, 175, pal, {"kind": "grid", "cols": 4, "colours": ["#e0b3ff", "#ff7ae6", "#7af2ff"], "gap": 22, "w": 12})
    a.roof_ring(cx, ry, w, "#7af2ff", 0.3)
    if a.broken:
        return
    # light beam up to a floating hologram crystal
    hy = ry - 120
    a.add(f'<polygon points="{cx-10},{ry} {cx+10},{ry} {cx+34},{hy+20} {cx-34},{hy+20}" fill="#7af2ff" opacity="0.18"/>')
    top, mid, bot, r = hy - 45, hy, hy + 40, 34
    a.add(f'<polygon points="{cx},{top} {cx+r},{mid} {cx},{bot} {cx-r},{mid}" fill="#b26bff" opacity="0.45"{a.glow(True)}/>')
    a.add(f'<polygon points="{cx},{top} {cx},{bot} {cx+r},{mid}" fill="#7af2ff" opacity="0.35"/>')
    a.add(f'<polygon points="{cx},{top} {cx+r},{mid} {cx},{bot} {cx-r},{mid}" fill="none" stroke="#e8d0ff" stroke-width="2"{a.glow()}/>')


def volt_hotel(a):
    pal = {"face": "#3a1010", "edge": "#ff3b3b"}
    cx, ry, w = a.box(84, 0, 370, pal, {"kind": "bands", "colours": ["#ff9a3c", "#ffd08a"], "gap": 22, "h": 7, "dark": 0.2})
    a.face_sign(CX, CY, 84, 0, "L", 10, a.Z(60), 9, a.Z(240), "#ff2b2b")
    a.roof_ring(cx, ry, w, "#ffd08a", 0.22)
    a.antenna(cx - 30, ry, 50, "#ff3b3b", 3)
    a.antenna(cx + 30, ry, 35, "#ffffff", 3)


def synth_lab(a):
    pal = {"face": "#123a2a", "edge": "#7dff3c"}
    cx, ry, w = a.box(116, 0, 115, pal, {"kind": "grid", "cols": 5, "colours": ["#7dff3c", "#d4ff9a"], "gap": 24, "w": 12})
    if a.broken:
        # collapsed dome: a dark cracked half shell
        a.add(f'<path d="M{cx-70},{ry} A70 22 0 0 1 {cx+70},{ry} Z" fill="#2a2a30" stroke="#5c5c68" stroke-width="3"/>')
        return
    rx, ry_e, dh = 78, 39, 80
    dome = f"M{cx-rx},{ry} A{rx} {dh} 0 0 1 {cx+rx},{ry} A{rx} {ry_e} 0 0 1 {cx-rx},{ry} Z"
    a.add(f'<path d="{dome}" fill="{a.grad("#9dff6a", "#0c5a40")}" opacity="0.55"/>')
    # dome ribs
    for t in (-0.5, 0, 0.5):
        a.add(f'<path d="M{cx + t*rx*0.9},{ry + ry_e*0.85*(1-abs(t))} Q{cx + t*rx*0.6},{ry-dh*1.2} {cx},{ry-dh}" '
              f'fill="none" stroke="#d4ff9a" stroke-width="2" opacity="0.8"/>')
    a.add(f'<path d="{dome}" fill="none" stroke="#7dff3c" stroke-width="3"{a.glow()}/>')
    a.antenna(cx, ry - dh, 30, "#ff4fd8", 3)


def glitch_market(a):
    pal_low = {"face": "#3d1a08", "edge": "#ff6a00"}
    pal_up = {"face": "#08343a", "edge": "#00e5c7"}
    a.box(122, 0, 85, pal_low, {"kind": "grid", "cols": 5, "colours": ["#ffb347", "#ff6a00"], "gap": 24, "w": 12})
    if not a.broken:
        # striped awnings over the shopfronts
        for m in (a.left_face(CX, CY, 122, 0), a.right_face(CX, CY, 122, 0)):
            stripes = "".join(f'<rect x="{u}" y="62" width="10" height="14" fill="{c}"/>'
                              for u, c in zip(range(6, 116, 10), ["#ff6a00", "#ffe0c2"] * 6))
            a.add(f'<g transform="{m}">{stripes}</g>')
    cx, ry, w = a.box(72, 85, 210, pal_up, {"kind": "grid", "cols": 3, "colours": ["#00e5c7", "#ff3df2"], "gap": 20}, ox=22, oy=-11)
    a.antenna(cx + 20, ry, 40, "#00e5c7", 3)
    if a.broken:
        return
    # glitch blocks floating off the side
    for x, y, s, c in ((cx - 95, ry + 20, 14, "#ff3df2"), (cx - 115, ry + 50, 9, "#00e5c7"),
                       (cx + 82, ry + 70, 11, "#ff3df2"), (cx - 80, ry - 10, 7, "#ffffff")):
        a.add(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{c}" opacity="0.9"{a.glow()}/>')


def orbit_relay(a):
    pal_base = {"face": "#1c2440", "edge": "#39a0ff"}
    pal_mast = {"face": "#c9d3e8", "edge": "#39a0ff", "roof": "#e4ebf7"}
    a.box(112, 0, 45, pal_base, {"kind": "bands", "colours": ["#39a0ff"], "gap": 20, "h": 5})
    cx, ry, w = a.box(48, 45, 290, pal_mast, None)
    if not a.broken:
        # red warning bands on the mast
        for m in (a.left_face(CX, CY, 48, a.Z(45)), a.right_face(CX, CY, 48, a.Z(45))):
            bands = "".join(f'<rect x="0" y="{v}" width="48" height="10" fill="#ff3b3b"/>' for v in (60, 140, 220))
            a.add(f'<g transform="{m}"{a.glow()}>{bands}</g>')
        # satellite dish
        dx, dy = cx + 4, ry - 30
        a.add(f'<line x1="{cx}" y1="{ry}" x2="{dx}" y2="{dy}" stroke="#9a9ab4" stroke-width="5"/>')
        a.add(f'<ellipse cx="{dx}" cy="{dy}" rx="46" ry="20" transform="rotate(-25 {dx} {dy})" '
              f'fill="{a.grad("#ffffff", "#8fa3c8")}" stroke="#39a0ff" stroke-width="3"{a.glow()}/>')
        a.add(f'<line x1="{dx}" y1="{dy}" x2="{dx+18}" y2="{dy-34}" stroke="#9a9ab4" stroke-width="3"/>')
        a.add(f'<circle cx="{dx+18}" cy="{dy-34}" r="5" fill="#39a0ff"{a.glow(True)}/>')
    a.antenna(cx - 30, ry + 6, 40, "#ff3b3b", 3)


BUILDINGS = {
    "Nexus Tower": nexus_tower,
    "Neon Spire": neon_spire,
    "Chrome Citadel": chrome_citadel,
    "Pulse Arcade": pulse_arcade,
    "Data Vault": data_vault,
    "Holo Plaza": holo_plaza,
    "Volt Hotel": volt_hotel,
    "Synth Lab": synth_lab,
    "Glitch Market": glitch_market,
    "Orbit Relay": orbit_relay,
}


def file_name(name, broken):
    return name.lower().replace(" ", "_") + ("_broken" if broken else "")


def main():
    out = Path(sys.argv[1])
    preview = "--preview" in sys.argv
    out.mkdir(parents=True, exist_ok=True)
    for name, draw in BUILDINGS.items():
        for broken in (False, True):
            a = Art(name, broken, preview)
            draw(a)
            svg = a.svg()
            stem = file_name(name, broken)
            if preview:
                (out / f"{stem}.svg").write_text(svg, encoding="utf-8")
            (out / f"{stem}.png").write_bytes(bytes(resvg_py.svg_to_bytes(svg_string=svg)))

    if preview:
        from PIL import Image, ImageDraw
        for broken in (False, True):
            sheet = Image.new("RGB", (CANVAS_W * 5, (CANVAS_H + 30) * 2), "#05060d")
            d = ImageDraw.Draw(sheet)
            for i, name in enumerate(BUILDINGS):
                im = Image.open(out / f"{file_name(name, broken)}.png").convert("RGB")
                x, y = (i % 5) * CANVAS_W, (i // 5) * (CANVAS_H + 30)
                sheet.paste(im, (x, y + 30))
                d.text((x + 12, y + 10), f"{i+1}. {name}" + (" (broken)" if broken else ""), fill="#ffffff")
            sheet.save(out / ("sheet_broken.png" if broken else "sheet_working.png"))
    print("done")


if __name__ == "__main__":
    main()
