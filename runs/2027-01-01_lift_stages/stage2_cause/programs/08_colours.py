# Are the two chart colours (house style: accent = before, critical = since) readable on the page and apart for colour-blind readers?
# Contrast by WCAG; distance in OKLab x100, normal view and simulated protan/deutan/tritan (Machado 2009, severity 1).
import math
M = {"normal": [[1,0,0],[0,1,0],[0,0,1]],
 "protan": [[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
 "deutan": [[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
 "tritan": [[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]]}
lin = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
rgb = lambda h: [lin(int(h[i:i+2], 16)/255) for i in (1, 3, 5)]
lum = lambda h: sum(a*b for a, b in zip((.2126, .7152, .0722), rgb(h)))
def con(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x+.05)/(y+.05)
def lab(v):
    r, g, b = [max(0, min(1, x)) for x in v]
    l = (.4122214708*r+.5363325363*g+.0514459929*b)**(1/3); m = (.2119034982*r+.6806995451*g+.1073969566*b)**(1/3); s = (.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    return (.2104542553*l+.7936177850*m-.0040720468*s, 1.9779984951*l-2.4285922050*m+.4505937099*s, .0259040371*l+.7827717662*m-.8086757660*s)
def dist(a, b, k):
    f = lambda h: lab([sum(M[k][i][j]*rgb(h)[j] for j in range(3)) for i in range(3)])
    return 100*math.dist(f(a), f(b))
for mode, a, b, bg in [("light", "#1F5C8B", "#A93226", "#FFFFFF"), ("dark", "#6BA8D4", "#DE8378", "#1D2126")]:
    print(mode, "contrast on page: before %.1f, since %.1f |" % (con(a, bg), con(b, bg)), "distance", {k: round(dist(a, b, k), 1) for k in M})
print("marks also differ in shape: circle = before, diamond = since")
