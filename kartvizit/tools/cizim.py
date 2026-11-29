# Generates the two card illustrations (aluminum profile / PPR-C pipe) as inline SVG.
# Units are mm; x = 0 is the card's left edge. Oblique projection: the section plane
# (u = depth, v = height, downward) maps to screen as x += KX*u, y += v - KY*u.
import math, json
KX, KY = 0.52, 0.30
RIGHT = 79.0            # right margin of the card content
def f(n): return f"{n:.2f}".rstrip('0').rstrip('.')
def pts(P): return " ".join(f"{f(x)},{f(y)}" for x, y in P)
def poly(P, fill, stroke=None, sw=0.12):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
    return f'<polygon points="{pts(P)}" fill="{fill}"{s}/>'

# ---------------- aluminum profile ----------------
def profile():
    D, H, t = 5.6, 3.0, 0.32       # section depth, height, wall
    fa, fh = 4.3, 0.85             # fin (glazing lip) at u = fa..fa+t, height fh above top
    X1 = RIGHT - KX * D            # x of the end cap's front edge
    Y = 0.85 + KY * D              # screen y of the front-top edge (leaves room for fin + rise)
    def P(x, u, v): return (x + KX * u, Y + v - KY * u)
    out = []
    # faces, back to front
    out.append(poly([P(0, fa + t, 0), P(X1, fa + t, 0), P(X1, D, 0), P(0, D, 0)], "#dfe4e8", "#8a959c"))      # top behind fin
    out.append(poly([P(0, fa, -fh), P(X1, fa, -fh), P(X1, fa + t, -fh), P(0, fa + t, -fh)], "#eef1f3", "#8a959c"))  # fin top
    out.append(poly([P(0, fa, 0), P(X1, fa, 0), P(X1, fa, -fh), P(0, fa, -fh)], "#c3cbd1", "#8a959c"))          # fin front
    out.append(poly([P(0, 0, 0), P(X1, 0, 0), P(X1, fa, 0), P(0, fa, 0)], "#e4e8eb", "#8a959c"))                # top
    out.append(poly([P(0, 0, 0), P(X1, 0, 0), P(X1, 0, H), P(0, 0, H)], "#b9c2c8", "#7c878f"))                  # front face
    out.append(f'<line x1="0" y1="{f(Y + .45)}" x2="{f(X1)}" y2="{f(Y + .45)}" stroke="#d9dfe3" stroke-width=".22"/>')   # highlight
    out.append(f'<line x1="0" y1="{f(Y + H - .35)}" x2="{f(X1)}" y2="{f(Y + H - .35)}" stroke="#a3adb4" stroke-width=".18"/>')
    # end cap: section outline (with fin) as cut material, chambers as hollow
    outline = [(0, 0), (fa, 0), (fa, -fh), (fa + t, -fh), (fa + t, 0), (D, 0), (D, H), (0, H)]
    out.append(poly([P(X1, u, v) for u, v in outline], "#8d989f", "#4f5a61", .14))
    w1, w2 = 1.75, 3.6             # internal webs
    for a, b in [(t, w1 - t / 2), (w1 + t / 2, w2 - t / 2), (w2 + t / 2, D - t)]:
        out.append(poly([P(X1, u, v) for u, v in [(a, t), (b, t), (b, H - t), (a, H - t)]], "#3c454b"))
    # a small thermal-break hint: two dark polyamide strips in the middle web zone
    height = Y + H
    return out, height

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
    Y = 0.85 + 0.6 - miny          # vertically centre against the profile's band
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
