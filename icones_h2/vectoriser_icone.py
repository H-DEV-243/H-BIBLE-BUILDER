#!/usr/bin/env python3
"""Vectorise un dessin d'icône H (PNG noir sur fond blanc) en SVG compact.

Usage : python3 scripts/vectoriser_icone.py dessin.png assets/h_icons/h_nom.svg
Dépendances : pip install potracer pillow numpy

Méthode (celle des 18 icônes de la bibliothèque) :
  1. rogne l'image au tracé (l'encre touche les 4 bords) ;
  2. agrandit x10 et adoucit, puis trace avec potrace (courbes de Bézier) ;
  3. `viewBox` collé au tracé, côté le plus long = 200 unités, coordonnées entières relatives ;
  4. `fill="currentColor"` : l'icône prend la couleur du texte / du thème.
"""
import sys
import numpy as np
import potrace
from PIL import Image, ImageFilter

UP, PAD, BOX = 10, 40, 200


def _seq(vals):
    out = ""
    for v in vals:
        s = str(v)
        out += s if (not out or s.startswith("-")) else " " + s
    return out


def vectoriser(png, opt=0.8):
    im = Image.open(png).convert("L")
    ys, xs = np.where(np.array(im) < 128)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    im = im.resize((im.width * UP, im.height * UP), Image.LANCZOS).filter(ImageFilter.GaussianBlur(UP * 0.6))
    arr = np.pad(np.array(im), PAD, constant_values=255)
    pl = potrace.Bitmap(arr >= 128).trace(turdsize=3, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY,
                                          alphamax=1.1, opticurve=True, opttolerance=opt)

    def bez(p0, p1, p2, p3, n=40):
        t = np.linspace(0, 1, n)[:, None]
        return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

    pts = []
    for c in pl:
        s = np.array([c.start_point.x, c.start_point.y])
        for sg in c.segments:
            e = np.array([sg.end_point.x, sg.end_point.y])
            if sg.is_corner:
                pts += [np.array([sg.c.x, sg.c.y]), e]
            else:
                pts.append(bez(s, np.array([sg.c1.x, sg.c1.y]), np.array([sg.c2.x, sg.c2.y]), e))
            s = e
    P = np.vstack([np.atleast_2d(p) for p in pts])
    x0, y0 = P.min(0)
    x1, y1 = P.max(0)
    w, h = x1 - x0, y1 - y0
    sc = BOX / max(w, h)
    W, H = round(w * sc), round(h * sc)
    sx, sy = W / w, H / h

    def R(x, y):
        return int(round((x - x0) * sx)), int(round((y - y0) * sy))

    d = ""
    for c in pl:
        cx, cy = R(c.start_point.x, c.start_point.y)
        d += "M" + _seq([cx, cy])
        for sg in c.segments:
            if sg.is_corner:
                a1, a2 = R(sg.c.x, sg.c.y), R(sg.end_point.x, sg.end_point.y)
                d += "l" + _seq([a1[0] - cx, a1[1] - cy, a2[0] - a1[0], a2[1] - a1[1]])
                cx, cy = a2
            else:
                p1, p2, e = R(sg.c1.x, sg.c1.y), R(sg.c2.x, sg.c2.y), R(sg.end_point.x, sg.end_point.y)
                d += "c" + _seq([p1[0] - cx, p1[1] - cy, p2[0] - cx, p2[1] - cy, e[0] - cx, e[1] - cy])
                cx, cy = e
        d += "z"
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" fill="currentColor">'
            '<path fill-rule="evenodd" d="%s"/></svg>\n' % (W, H, d))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    open(sys.argv[2], "w", encoding="utf-8").write(vectoriser(sys.argv[1]))
