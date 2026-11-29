# Generates the two card illustrations (aluminum profile / PPR-C pipe) as inline SVG.
# Units are mm; x = 0 is the card's left edge. Oblique projection: the section plane
# (u = depth, v = height, downward) maps to screen as x += KX*u, y += v - KY*u.
import math, json
KX, KY = 0.80, 0.32
PD, PH = 6.0, 3.8          # profile section depth / height (mm on the card)
RIGHT = 79.0            # right margin of the card content
def f(n): return f"{n:.2f}".rstrip('0').rstrip('.')
def pts(P): return " ".join(f"{f(x)},{f(y)}" for x, y in P)
def poly(P, fill, stroke=None, sw=0.12):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
    return f'<polygon points="{pts(P)}" fill="{fill}"{s}/>'

# ---------------- aluminum profile ----------------
# Thermally broken window frame (kasa) profile, modelled on img/pencere-kesit.webp:
# outer aluminum shell (taller, forms the sash stop), two polyamide bridges with an
# insulation cavity between them, inner aluminum shell with three chambers.
# Long faces are anthracite (RAL 7016 powder coat); the cut end shows bare aluminum.
def profile():
    D, H, t = PD, PH, 0.24        # section depth (u), height (v, downward), wall
    uo = 2.04                      # outer shell: u 0..uo, v 0..H
    ui, vi0, vi1 = 3.36, 0.3, 3.5    # inner shell: u ui..D, v vi0..vi1
    pb = [(0.62, 0.92), (2.88, 3.18)]  # polyamide bridges (v ranges)
    X1 = RIGHT - KX * D
    Y = 0.4 + KY * D
    def P(x, u, v): return (x + KX * u, Y + v - KY * u)
    def face_top(u0, u1, v, col):   # horizontal face along the bar
        return poly([P(0, u0, v), P(X1, u0, v), P(X1, u1, v), P(0, u1, v)], col, "#262c30", .08)
    def face_front(u, v0, v1, col): # face looking at the viewer along the bar
        return poly([P(0, u, v0), P(X1, u, v0), P(X1, u, v1), P(0, u, v1)], col, "#262c30", .08)
    out = []
    # body, back to front
    out.append(face_top(ui, D, vi0, "#59626a"))          # inner shell top
    out.append(face_front(ui, vi0, pb[0][0], "#3f474d")) # inner shell wall above the bridge
    out.append(face_top(uo, ui, pb[0][0], "#1d2124"))    # polyamide bridge, seen in the groove
    out.append(face_top(0, uo, 0, "#646d74"))            # outer shell top
    out.append(face_front(0, 0, H, "#3b4247"))           # outer face, anthracite
    out.append(f'<line x1="0" y1="{f(Y + .12)}" x2="{f(X1)}" y2="{f(Y + .12)}" stroke="#6b747b" stroke-width=".14"/>')  # edge highlight
    # end cap: bare aluminum section
    AL, ALS, CH = "#d3d9dd", "#59646b", "#5d666d"
    def cap(rect_or_pts, fill, stroke=None, sw=.08):
        if len(rect_or_pts) == 4 and not isinstance(rect_or_pts[0], tuple):
            u0, v0, u1, v1 = rect_or_pts
            rect_or_pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        return poly([P(X1, u, v) for u, v in rect_or_pts], fill, stroke, sw)
    # insulation cavity between the bridges (open, so it reads dark)
    out.append(cap((uo, pb[0][1], ui, pb[1][0]), "#3a4247"))
    # shells
    out.append(cap((0, 0, uo, H), AL, ALS))
    out.append(cap((ui, vi0, D, vi1), AL, ALS))
    # chambers: outer shell (two tall), inner shell (one tall + two stacked)
    for r in [(t, t, 0.95, H - t), (0.95 + t, t, uo - t, H - t),
              (ui + t, vi0 + t, 4.3, vi1 - t),
              (4.3 + t, vi0 + t, D - t, 1.8), (4.3 + t, 1.8 + t, D - t, vi1 - t)]:
        out.append(cap(r, CH))
    # polyamide bridges: dog-bone strips hooked into both shells
    for v0, v1 in pb:
        out.append(cap((uo - .2, v0, ui + .2, v1), "#1d2124"))
        for uu in (uo - .3, ui + .05):
            out.append(cap((uu, v0 - .14, uu + .25, v1 + .14), "#1d2124"))
    return out, Y + H

# ---------------- PPR-C pipe ----------------
def pipe():
    R, r = 2.05, 1.38              # outer / inner radius (≈ Ø25 × 4,2 look)
    # ellipse of a circle centred (uc, vc) = (R, R) in section coords
    def E(cx, cy, rad, n=120, uc=R, vc=R):
        return [(cx + KX * (uc + rad * math.cos(a)), cy + (vc + rad * math.sin(a)) - KY * (uc + rad * math.cos(a)))
                for a in [2 * math.pi * i / n for i in range(n)]]
    probe = E(0, 0, R)
    maxx = max(p[0] for p in probe); miny = min(p[1] for p in probe)
    X1 = RIGHT - maxx
    Y = 0.4 + (KY * PD + PH - (max(p[1] for p in probe) - miny)) / 2 - miny   # centre on the profile's band
    end = E(X1, Y, R)
    top = min(end, key=lambda p: p[1]); bot = max(end, key=lambda p: p[1])
    # body hull: left card edge, along top tangent, right arc of the end ellipse, back along bottom
    i_top, i_bot = end.index(top), end.index(bot)
    n = len(end)
    # walk from bottom tangent to top tangent through the rightmost point (decreasing angle)
    arc = []
    i = i_bot
    while True:
        arc.append(end[i])
        if i == i_top: break
        i = (i - 1) % n
    if max(p[0] for p in arc) < max(p[0] for p in end) - 1e-6:   # wrong direction, walk the other way
        arc = []; i = i_bot
        while True:
            arc.append(end[i])
            if i == i_top: break
            i = (i + 1) % n
    hull = [(0, top[1])] + list(reversed(arc)) + [(0, bot[1])]
    # bands: clip hull to horizontal strips for simple cylinder shading
    def clip(Pg, y0, y1):
        def cut(Pg, keep, yb):
            res = []
            for k in range(len(Pg)):
                a, b = Pg[k], Pg[(k + 1) % len(Pg)]
                ia, ib = keep(a[1]), keep(b[1])
                if ia: res.append(a)
                if ia != ib:
                    tt = (yb - a[1]) / (b[1] - a[1]); res.append((a[0] + tt * (b[0] - a[0]), yb))
            return res
        return cut(cut(Pg, lambda y: y >= y0, y0), lambda y: y <= y1, y1)
    y_t, y_b = top[1], bot[1]; h = y_b - y_t
    bands = [(0, .14, "#d7dde1"), (.14, .38, "#f4f6f7"), (.38, .7, "#e6eaed"), (.7, .88, "#d2d8dc"), (.88, 1, "#bcc4ca")]
    out = []
    for a, b, col in bands:
        out.append(poly(clip(hull, y_t + a * h, y_t + b * h), col))
    out.append(f'<polyline points="{pts(hull[:-1])}" fill="none" stroke="#8a959c" stroke-width=".12"/>')
    out.append(f'<line x1="0" y1="{f(y_b)}" x2="{f(bot[0])}" y2="{f(y_b)}" stroke="#8a959c" stroke-width=".12"/>')
    # print line along the pipe, like a real PPR-C pipe
    txt_y = y_t + .62 * h
    label = "PPR-C  Ø25×4,2  PN20  SDR6  ·  YAY MÜHENDİSLİK  ·  "
    printed = (label * 4)[:int((X1 - 2.5) / 0.68)]
    printed = printed[:printed.rfind("·")].rstrip()      # end on a whole word, never mid-token
    out.append(f'<text x="1.5" y="{f(txt_y)}" font-family="IBM Plex Mono, ui-monospace, monospace" font-size="1.05" letter-spacing=".05" fill="#8a949b">{printed}</text>')
    out.append(f'<line x1="0" y1="{f(y_t + .26 * h)}" x2="{f(X1 + KX * R)}" y2="{f(y_t + .26 * h)}" stroke="#b4432f" stroke-width=".22"/>')  # hot-water stripe
    # cover text overrun beyond the end with the end face
    out.append(poly(end, "#e9edf0", "#6f7a81", .14))                     # cut ring
    out.append(poly(E(X1, Y, r), "#3c454b"))                             # bore
    return out, y_b

pr, h1 = profile(); pp, h2 = pipe()
H = max(h1, h2) + .3
def svg(items, label):
    return (f'<svg class="art" viewBox="0 0 {f(RIGHT + 1)} {f(H)}" role="img" aria-label="{label}">'
            + "".join(items) + '</svg>')
json.dump({"H": round(H, 2), "W": RIGHT + 1, "profile": svg(pr, "Alüminyum profil, sağ uçta kesiti görünüyor"),
           "pipe": svg(pp, "PPR-C boru, sağ uçta kesiti görünüyor")}, open(__file__.replace("cizim.py", "cizim.json"), "w"), ensure_ascii=False)
print("H", H)
