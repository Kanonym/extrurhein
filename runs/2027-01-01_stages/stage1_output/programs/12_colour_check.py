#!/usr/bin/env python3
"""Are the chart colours far enough apart, also for red-green colour blindness? OKLab distance x 100 after a Machado 2009 simulation; contrast of labels."""
M = {"normal": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
     "protan": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
     "deutan": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]}
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def rgb(h): return [lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]
def oklab(r, g, b):
    l, m, s = (max(0, x) ** (1 / 3) for x in (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b, 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b, 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b))
    return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
def dist(a, b, mode):
    f = lambda h: oklab(*[sum(M[mode][i][j] * rgb(h)[j] for j in range(3)) for i in range(3)])
    return 100 * sum((x - y) ** 2 for x, y in zip(f(a), f(b))) ** 0.5
def contrast(a, b):
    L = lambda h: sum(w * c for w, c in zip((0.2126, 0.7152, 0.0722), rgb(h))); x, y = sorted((L(a), L(b)), reverse=True); return (x + 0.05) / (y + 0.05)
SETS = {"light": dict(first="#1F5C8B", rework="#D9822B", ready="#C3C9CF", service="#767F88", surface="#FFFFFF"), "dark": dict(first="#6BA8D4", rework="#E39A4D", ready="#4A525A", service="#8D969E", surface="#1D2126")}
for mode, s in SETS.items():
    k = ["first", "rework", "ready", "service"]
    for a, b in zip(k, k[1:]): print(mode, a, "-", b, {m: round(dist(s[a], s[b], m), 1) for m in M})
    print(mode, "contrast of each fill against the surface", {x: round(contrast(s[x], s["surface"]), 2) for x in k})
print("label contrast, light: white on first %.1f, ink on rework %.1f, ink on ready %.1f" % (contrast("#FFFFFF", "#1F5C8B"), contrast("#1A1D21", "#D9822B"), contrast("#1A1D21", "#C3C9CF")))
print("label contrast, dark: dark ink on first %.1f, dark ink on rework %.1f, light ink on ready %.1f" % (contrast("#15181B", "#6BA8D4"), contrast("#15181B", "#E39A4D"), contrast("#E8EAEC", "#4A525A")))
