"""Las pinturas del sitio. Uso: python3 escenas.py [nombre …]   (sin nombres, todas)."""
import sys, os
import numpy as np
from acuarela import Lienzo, mat, elipse, _ruido
from figuras import *

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')


def cresta(L, y, amp, esc, semilla, abajo=None):
    """Línea de cerros: devuelve la máscara desde la cresta hacia abajo."""
    r = np.random.default_rng(semilla)
    n = (_ruido(4, L.W, esc, r)[1] + .4 * _ruido(4, L.W, esc / 3.2, r)[1] + .12 * _ruido(4, L.W, esc / 12, r)[1])
    yy = np.mgrid[0:L.H, 0:L.W][0]
    k = np.clip(yy - (y - n[None] * amp), 0, 1).astype(np.float32)
    if abajo: k *= np.clip(1 - (yy - y) / abajo, 0, 1) ** 1.3
    return k


def bosque(L, y, alto, n, semilla, x0=0, x1=None):
    """Franja de árboles lejanos hechos de toques redondos; se deshacen en niebla por abajo."""
    r = np.random.default_rng(semilla); x1 = x1 or L.W
    t = []
    for x in np.sort(r.uniform(x0, x1, n)):
        h, w = alto * r.uniform(.45, 1.1), alto * r.uniform(.35, .7)
        for _ in range(26):
            a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .5
            s = alto * r.uniform(.10, .26)
            t.append((x + np.cos(a) * q * w * .5, y - h * .62 + np.sin(a) * q * h * .42, s * 1.5, s, r.uniform(0, 180)))
        t.append((x, y - h * .2, h * .7, alto * .05, 90))
    k = L.toques(t)
    yy = np.mgrid[0:L.H, 0:L.W][0]
    return k * np.clip((y - yy) / alto * 1.25 + .12, 0, 1)


def juncos(L, zonas, semilla, alto, g=3):
    r = np.random.default_rng(semilla); t = []
    for x0, x1, y0, y1, n in zonas:
        for _ in range(n):
            x, y, h, c = r.uniform(x0, x1), r.uniform(y0, y1), alto * r.uniform(.5, 1.2), r.normal(0, .28)
            t.append((f'M{x},{y} Q{x+c*h*.2},{y-h*.6} {x+c*h},{y-h}', g * r.uniform(.6, 1.4)))
    return L.trazo(*t)


def amanecer(ancho, alto, vertical, ruta):
    L = Lienzo(ancho, alto, 11)
    u = alto / 1250 if not vertical else ancho / 1000 * 1.0
    hz = .56 * alto if not vertical else .60 * alto            # orilla lejana
    sol = (.532 * ancho, .462 * alto) if not vertical else (.66 * ancho, .515 * alto)
    f = hz / alto
    # cielo
    L.mancha(L.todo(), (.36, .62, .62), 1, borde=0, varia=.35, grad=L.vert((0, .72), (f * .45, .40), (f * .8, .12), (f, .05), (f + .02, 0), (1, 0)))
    L.mancha(L.todo(), (.96, .62, .48), 1, borde=0, varia=.3, grad=L.vert((0, 0), (f * .35, .08), (f * .72, .62), (f, .72), (f + .02, 0), (1, 0)))
    L.reserva(L.halo(*sol, 420 * u, 1.6), .7, color=(1, .95, .86))
    R = 74 * u
    L.mancha(L.relleno(elipse(*sol, R, R)), (.96, .38, .22), .95, tiembla=1, sangrado=1.2, borde=.35, varia=.15)
    # agua
    yy = np.mgrid[0:alto, 0:ancho][0]
    agua = (yy > hz).astype(np.float32)
    L.mancha(agua, (.42, .66, .66), 1, tiembla=0, borde=0, varia=.35, grad=L.vert((f, .25), (f + .14, .5), (1, 1.05)))
    L.mancha(agua, (.97, .68, .52), .5, tiembla=0, borde=0, grad=L.vert((f, 1), (f + .2, .5), (1, .1)))
    # cerros
    for y, am, esc, col, d, s in ((.80, 46, 420, (.60, .74, .80), .7, 3), (.88, 34, 300, (.52, .70, .74), .8, 5)):
        L.mancha(cresta(L, hz * y, am * u, esc * u, s, 230 * u) * (1 - agua), col, d, tiembla=1.5, sangrado=1.2, borde=.12)
    L.mancha(bosque(L, hz + 2, 120 * u, int(ancho / (34 * u)), 8), (.42, .66, .66), .62, tiembla=2, sangrado=1.6, borde=.1)
    L.mancha(bosque(L, hz + 4, 84 * u, int(ancho / (44 * u)), 9), (.28, .52, .52), .72, tiembla=2, sangrado=1.1, borde=.2)
    # niebla sobre la orilla
    nb = np.exp(-((yy - hz * 1.005) / (26 * u)) ** 2) * np.clip(.62 + .4 * L.nube, 0, 1)
    L.reserva(nb.astype(np.float32), .85, color=(.99, .94, .89), tiembla=0, sangrado=8)
    # reflejos
    r = np.random.default_rng(3); t = []
    for _ in range(46):
        k = r.uniform(0, 1) ** 1.2; y = hz + 14 * u + k * (alto - hz) * .72
        t.append((sol[0] + r.normal(0, 14 + 50 * k) * u, y, (50 + 130 * k) * u * r.uniform(.4, 1.2), (4 + 7 * k) * u, 0))
    L.mancha(L.toques(t), (.97, .46, .30), .62, tiembla=1.5, sangrado=1.2, borde=.2)
    t = [(r.uniform(0, ancho), hz + (k := r.uniform(0, 1) ** 1.3) * (alto - hz), (80 + 300 * k) * u * r.uniform(.5, 1), (2.5 + 5 * k) * u, r.normal(0, .6)) for _ in range(120)]
    L.mancha(L.toques(t), (.34, .58, .60), .42, tiembla=2, sangrado=1.4, borde=.1)
    t = [(r.uniform(0, ancho), hz + (k := r.uniform(.05, 1)) * (alto - hz), (60 + 260 * k) * u * r.uniform(.4, 1), (2 + 4 * k) * u, 0) for _ in range(60)]
    L.reserva(L.toques(t), .5, color=(1, .96, .92), sangrado=1.2)

    # orilla propia
    if not vertical:
        o = f'M0,{.70*alto} C{.10*ancho},{.71*alto} {.24*ancho},{.755*alto} {.36*ancho},{.80*alto} C{.45*ancho},{.835*alto} {.50*ancho},{.90*alto} {.46*ancho},{alto*1.02} L0,{alto*1.02} Z'
        arb, talla = (.115 * ancho, .775 * alto), .82 * alto
        px, py, ps = .235 * ancho, .845 * alto, 1.02 * u
        g1, g2 = (.625 * ancho, .875 * alto, .84 * u), (.90 * ancho, .815 * alto, .74 * u)
        zonas = [(0, .10 * ancho, .93 * alto, 1.05 * alto, 40), (.36 * ancho, .48 * ancho, .86 * alto, 1.03 * alto, 46), (.93 * ancho, ancho, .96 * alto, 1.06 * alto, 34)]
    else:
        o = f'M0,{.775*alto} C{.3*ancho},{.785*alto} {.58*ancho},{.82*alto} {.74*ancho},{.865*alto} C{.90*ancho},{.90*alto} {.86*ancho},{.96*alto} {.80*ancho},{alto*1.02} L0,{alto*1.02} Z'
        arb, talla = (.06 * ancho, .815 * alto), .84 * alto
        px, py, ps = .20 * ancho, .93 * alto, 1.12 * u
        g1, g2 = (.56 * ancho, .775 * alto, .62 * u), (.95 * ancho, .735 * alto, .54 * u)
        zonas = [(.70 * ancho, .9 * ancho, .93 * alto, 1.05 * alto, 40), (0, .1 * ancho, .97 * alto, 1.05 * alto, 20)]
    k = L.relleno(o)
    L.reserva(k, .75, tiembla=4 * u)
    L.mancha(k, (.62, .60, .36), 1.0, tiembla=4 * u, sangrado=1.2, borde=.5, varia=.45)
    L.mancha(k, (.40, .42, .30), .8, tiembla=6 * u, sangrado=9 * u, borde=0, varia=.4, grad=L.vert((.7, .0), (.86, .5), (1, 1.15)))
    # reflejo oscuro bajo la orilla
    rng = np.random.default_rng(21)
    if vertical: rama(L, -10, .015 * alto, 1, 560 * u, rng, u); rama(L, ancho + 10, .0 * alto, -1, 400 * u, rng, u)
    else: arbol(L, *arb, talla, rng, copa=1.15)
    L.mancha(L.relleno(elipse(px + 200 * ps, py + 398 * ps * 0 + 2, 190 * ps, 16 * ps)), (.36, .34, .28), 1.1, tiembla=2, sangrado=6 * u, borde=0)
    # hierba
    t = [(r.uniform(0, (.46 if not vertical else .8) * ancho), r.uniform(.80, 1.0) * alto) for _ in range(420)]
    h = L.trazo(*[(f'M{x},{y} Q{x+r.normal(0,4)*u},{y-14*u} {x+r.normal(0,12)*u},{y-r.uniform(14,34)*u}', 2.4 * u) for x, y in t]) * L.relleno(o)
    L.mancha(h, (.34, .44, .28), .8, tiembla=1, sangrado=.5, borde=0)
    poeta(L, mat(px, py - 400 * ps, ps), ps)
    # grullas y su reflejo
    for (gx, gy, gs), pose, esp in ((g1, 'alta', False), (g2, 'baja', True)):
        L.mancha(L.toques([(gx + (150 if not esp else -150) * gs, gy + 4 * gs + i * 13 * gs, (150 - i * 15) * gs, 5 * gs, 0) for i in range(7)]), (.36, .46, .54), .6, tiembla=2, sangrado=1.4 * u, borde=0)
        grulla(L, mat(gx, gy - 400 * gs, gs, espejo=esp), max(.6, gs), pose)
    L.mancha(juncos(L, zonas, 5, 150 * u, 4 * u), (.26, .40, .34), .95, tiembla=1, sangrado=.5, borde=.2)
    # aves lejanas
    L.guardar(os.path.join(SAL, ruta), 84)


def _suelo(L, y, alto, semilla, claro, oscuro, borde=26):
    k = cresta(L, y, borde, 700, semilla)
    L.reserva(k, .8, tiembla=2)
    L.mancha(k, claro, 1, tiembla=3, sangrado=1.4, borde=.4, varia=.35)
    L.mancha(k, oscuro, 1, tiembla=6, sangrado=8, borde=0, varia=.4, grad=L.vert((y / L.H, .1), (1, 1.2)))
    return k


def hormiguero(viejo, ruta):
    """El bosque donde Ratnakara se sienta a repetir. Lo demás lo hacen las hormigas (js/hormigas.js)."""
    W, H = 1800, 1350; L = Lienzo(W, H, 31)
    L.mancha(L.todo(), (.93, .72, .42), 1, borde=0, varia=.3, grad=L.vert((0, .95), (.45, .55), (.75, .8), (1, 1)))
    L.mancha(L.todo(), (.62, .50, .46), 1, borde=0, varia=.3, grad=L.vert((0, .55), (.4, .12), (.7, .15), (1, .3)))
    L.reserva(L.halo(W / 2, H * .60, 760, 1.4), .62, color=(1, .95, .82))
    r = np.random.default_rng(4)
    for col, d, n, g, y in (((.80, .66, .52), .8, 15, 34, .74), ((.66, .50, .42), .9, 10, 54, .79), ((.42, .30, .28), 1.1, 7, 92, .86)):
        t = []
        for x in np.linspace(-20, W + 20, n) + r.normal(0, 40, n):
            if abs(x - W / 2) < (150 + g * 4.2): continue
            q = r.normal(0, 26)
            t.append(f'M{x-g*.75},{y*H} C{x-g*.45},{y*H-60} {x-g*.42+q},{H*.4} {x-g*.4+q*1.6},-10 L{x+g*.4+q*1.6},-10 C{x+g*.42+q},{H*.4} {x+g*.45},{y*H-60} {x+g*.8},{y*H} Z')
        gr = L.vert((0, 1), (y - .2, .85), (y, .35), (1, .35)) if g < 80 else None
        L.mancha(L.relleno(*t), col, d, tiembla=3, sangrado=1.2, borde=.45, varia=.2, grad=gr)
    t = [(r.uniform(0, W), r.uniform(-10, 230) + 130 * abs(np.cos(3.14 * i / 900)), r.uniform(26, 62), r.uniform(10, 20), r.uniform(0, 180)) for i in range(900)]
    L.mancha(L.toques(t[:430]), (.78, .62, .34), .9, tiembla=2, sangrado=2, borde=.2)
    L.mancha(L.toques(t[430:]), (.46, .40, .26), .9, tiembla=2, sangrado=.8, borde=.3)
    _suelo(L, .80 * H, H, 5, (.82, .58, .36), (.48, .32, .26))
    h = [(r.uniform(0, W), r.uniform(.84, 1.02) * H) for _ in range(300)]
    L.mancha(L.trazo(*[(f'M{x},{y} Q{x+r.normal(0,4)},{y-14} {x+r.normal(0,14)},{y-r.uniform(12,36)}', 2.4) for x, y in h if abs(x - W / 2) > 330]), (.42, .32, .20), .9, tiembla=1, sangrado=.5, borde=0)
    t = [(r.uniform(0, W), r.uniform(.83, 1.0) * H, r.uniform(16, 34), r.uniform(6, 12), r.uniform(0, 180)) for _ in range(120)]
    L.mancha(L.toques(t), (.72, .40, .22), .9, tiembla=1, sangrado=.6, borde=.3)
    s = 1.0; px, py = W / 2 - 185 * s, .885 * H
    L.mancha(L.relleno(elipse(W / 2, py + 2, 200, 17)), (.38, .28, .26), 1.1, tiembla=2, sangrado=7, borde=0)
    poeta(L, mat(px, py - 400 * s, s), s, tela=(.80, .56, .36) if not viejo else OCRE, tela2=(.56, .34, .22) if not viejo else OCRE2, barba=1. if viejo else .5, escribe=False)
    L.guardar(os.path.join(SAL, ruta), 80)


def lamento():
    """La grulla que queda. La mitad inferior es agua libre: ahí caen las sílabas."""
    W, H = 2000, 1400; L = Lienzo(W, H, 43); hz = .36 * H
    L.mancha(L.todo(), (.66, .72, .80), 1, borde=0, varia=.2, grad=L.vert((0, .95), (.3, .35), (.37, .3), (.5, .7), (1, 1.35)))
    L.mancha(L.todo(), (.80, .80, .82), .5, borde=0, varia=.35)
    L.mancha(cresta(L, hz * .70, 30, 460, 4, 220), (.62, .68, .76), .7, tiembla=1.5, sangrado=2, borde=.1)
    L.mancha(bosque(L, hz + 3, 120, 60, 12), (.52, .60, .68), .7, tiembla=2, sangrado=2, borde=.1)
    yy = np.mgrid[0:H, 0:W][0]
    L.reserva(np.exp(-((yy - hz) / 34) ** 2).astype(np.float32), .85, color=(.95, .95, .95), tiembla=0, sangrado=6)
    r = np.random.default_rng(8)
    t = [(r.uniform(0, W), hz + (k := r.uniform(0, 1) ** 1.2) * (H - hz), (90 + 320 * k) * r.uniform(.5, 1), 2.5 + 4.5 * k, r.normal(0, .5)) for _ in range(90)]
    L.mancha(L.toques(t), (.48, .56, .66), .4, tiembla=2, sangrado=1.4, borde=.1)
    gx, gy, s = 1330, .60 * H, 1.25
    # reflejo
    R = Lienzo(W, H, 43); R.img[:] = 1
    grulla(R, mat(gx, gy - 400 * s, s, espejo=False), s, 'baja', cuello_d=1.35)
    ref = R.img[int(gy - 400 * s):int(gy)][::-1]; y0 = int(gy) + 4; n = min(len(ref), H - y0)
    from scipy.ndimage import gaussian_filter
    ref = gaussian_filter(ref[:n], (5, 2.5, 0)); f = np.linspace(.62, .10, n)[:, None, None]
    fila = np.arange(n); des = (np.sin(fila / 5.) * (1 + fila / 60.)).astype(int)
    ref = np.stack([np.roll(ref[i], des[i], 0) for i in range(n)])
    ref = ref / np.maximum(R.img[0, 0], .01)
    L.img[y0:y0 + n] *= 1 - f * (1 - np.clip(ref, 0, 1))
    L.mancha(L.toques([(gx + 190, gy + 3 + i * 12, 170 - i * 16, 4.5, 0) for i in range(7)]), (.40, .46, .56), .6, tiembla=2, sangrado=1.4, borde=0)
    grulla(L, mat(gx, gy - 400 * s, s), s, 'baja', cuello_d=1.35)
    # la pluma que quedó flotando
    m = mat(gx - 150, gy + 96, 1., rot=-9)
    L.reserva(L.relleno('M0,0 C30,-20 90,-24 130,-6 C96,12 40,14 0,0 Z', m=m), .95, tiembla=.6)
    L.mancha(L.relleno('M0,0 C30,-20 90,-24 130,-6 C96,12 40,14 0,0 Z', m=m), (.60, .66, .74), .7, tiembla=.6, sangrado=.6, borde=.6)
    L.mancha(L.trazo('M-16,3 C30,-4 80,-8 126,-6', g=2, m=m), TINTA, .8, tiembla=.4, sangrado=.3, borde=0)
    L.mancha(L.relleno('M4,0 C16,-8 30,-12 40,-14 C40,-4 36,4 30,7 C20,6 10,4 4,0 Z', m=m), (.84, .16, .14), 1.1, tiembla=1.2, sangrado=1.6, borde=.2)
    L.mancha(juncos(L, [(W - 130, W + 10, .56 * H, .70 * H, 34)], 6, 230, 5), (.38, .44, .50), .95, tiembla=1.4, sangrado=.6, borde=.2)
    L.guardar(os.path.join(SAL, 'lamento.webp'), 80)


def noche():
    """El ashram: Sita en la puerta, los gemelos aprenden el poema."""
    W, H = 2000, 1250; L = Lienzo(W, H, 57)
    L.mancha(L.todo(), (.22, .32, .52), 1, borde=0, varia=.22, grad=L.vert((0, 1.35), (.45, .95), (.7, .72), (1, 1)))
    L.mancha(L.todo(), (.60, .44, .66), .5, borde=0, varia=.3, grad=L.vert((0, .2), (.6, 1), (1, .4)))
    r = np.random.default_rng(6)
    L.reserva(L.toques([(r.uniform(0, W), r.uniform(0, .5) * H, q := r.uniform(2, 5.5), q, 0) for _ in range(190)]), .85, color=(1, .96, .86), tiembla=0, sangrado=.5)
    L.mancha(bosque(L, .76 * H, 330, 26, 14), (.20, .30, .44), .75, tiembla=3, sangrado=2.5, borde=.15)
    L.mancha(bosque(L, .79 * H, 230, 30, 15), (.12, .20, .32), .8, tiembla=3, sangrado=1.2, borde=.25)
    luz = L.halo(1430, .70 * H, 760, 1.5)
    L.reserva(luz, .60, color=(1, .74, .42))
    _suelo(L, .79 * H, H, 9, (.42, .38, .44), (.24, .26, .38), 12)
    L.reserva(L.halo(1300, .84 * H, 620, 1.3) * L.vert((.78, 0), (.80, 1), (1, .6)), .55, color=(1, .70, .38))
    # choza
    x, y = 1560, .86 * H
    L.reserva(L.relleno(f'M{x-230},{y-300} L{x+300},{y-300} L{x+290},{y} L{x-224},{y} Z'), .9)
    L.mancha(L.relleno(f'M{x-230},{y-300} L{x+300},{y-300} L{x+290},{y} L{x-224},{y} Z'), (.62, .36, .22), 1.1, borde=.4)
    L.mancha(L.relleno(f'M{x+70},{y-300} L{x+300},{y-300} L{x+290},{y} L{x+110},{y} Z'), (.36, .24, .28), .9, sangrado=30, borde=0)
    puerta = f'M{x-150},{y} L{x-150},{y-190} C{x-150},{y-270} {x+10},{y-270} {x+10},{y-190} L{x+10},{y} Z'
    L.reserva(L.relleno(puerta), 1, color=(1, .86, .54)); L.mancha(L.relleno(puerta), (.98, .74, .34), .6, borde=.8, ancho_borde=16)
    techo = f'M{x-330},{y-236} C{x-210},{y-360} {x-60},{y-500} {x+30},{y-560} C{x+130},{y-490} {x+290},{y-350} {x+400},{y-226} C{x+280},{y-262} {x-200},{y-272} {x-330},{y-236} Z'
    L.reserva(L.relleno(techo), .92, tiembla=4); L.mancha(L.relleno(techo), (.62, .46, .30), 1.4, tiembla=5, borde=.5)
    L.mancha(L.trazo(*[(f'M{x+30+k*.14},{y-548} Q{x+30+k*.6},{y-430} {x+30+k},{y-250}', 4) for k in np.linspace(-340, 350, 34)]), (.30, .20, .20), .9, tiembla=3, sangrado=.6, borde=0)
    L.mancha(L.relleno(techo), (.40, .36, .52), .7, sangrado=20, borde=0, grad=L.vert((.30, 1), (.68, 0)))
    sita(L, mat(x - 290 + 58, y - 400 * .66 + 4, .66), .8)
    # figuras
    for cx, w in ((640, 190), (1040, 120), (1225, 120)):
        L.mancha(L.relleno(elipse(cx + 20, .915 * H + (0 if cx > 1000 else 4), w, 13)), (.22, .18, .28), 1.2, tiembla=2, sangrado=6, borde=0)
    poeta(L, mat(450, .918 * H - 400, 1.), 1., escribe=False)
    nino(L, mat(1210, .915 * H - 400 * .92, .92, espejo=True), .92, vina=True)
    nino(L, mat(1420, .925 * H - 400 * .92, .92, espejo=True), .92, tela=(.94, .74, .34))
    # lámpara
    lx, ly = 930, .925 * H
    L.reserva(L.halo(lx, ly - 34, 230, 2), .75, color=(1, .80, .46))
    L.mancha(L.relleno(f'M{lx-34},{ly-14} C{lx-24},{ly+12} {lx+24},{ly+12} {lx+40},{ly-16} Z'), (.52, .26, .16), 1.4, borde=.4)
    fl = f'M{lx+14},{ly-14} C{lx-2},{ly-30} {lx+10},{ly-46} {lx+16},{ly-64} C{lx+28},{ly-44} {lx+36},{ly-28} {lx+14},{ly-14} Z'
    L.reserva(L.relleno(fl), 1, color=(1, .95, .74)); L.mancha(L.relleno(fl), (1, .70, .26), .6, borde=.9, ancho_borde=8)
    # la sombra de la noche entra por la izquierda y baña las figuras apenas
    xx = np.mgrid[0:H, 0:W][1] / W
    L.mancha(L.todo(), (.42, .46, .68), .55, borde=0, varia=.1, grad=np.clip(1 - np.abs(xx - .60) * 2.4, 0, 1).astype(np.float32) * -.9 + 1)
    L.mancha(juncos(L, [(-10, 330, .98 * H, 1.06 * H, 40), (W - 300, W, .98 * H, 1.06 * H, 36)], 6, 190, 5), (.12, .18, .28), 1., tiembla=1.4, sangrado=.6, borde=.2)
    L.guardar(os.path.join(SAL, 'noche.webp'), 80)


def dictado():
    """Vyasa dicta y Ganesha escribe, en una isla del Yamuna."""
    W, H = 2000, 1250; L = Lienzo(W, H, 71); hz = .60 * H
    L.mancha(L.todo(), (.78, .46, .58), 1, borde=0, varia=.3, grad=L.vert((0, .85), (.35, .55), (.6, .2), (1, .7)))
    L.mancha(L.todo(), (.98, .70, .38), 1, borde=0, varia=.3, grad=L.vert((0, .12), (.35, .4), (.6, .85), (.7, .5), (1, .2)))
    L.reserva(L.halo(1000, hz * .84, 640, 1.5), .6, color=(1, .93, .76))
    L.mancha(cresta(L, hz * .86, 30, 420, 3, 220), (.72, .56, .70), .7, tiembla=1.5, sangrado=1.5, borde=.1)
    L.mancha(bosque(L, hz + 3, 110, 60, 22), (.54, .40, .58), .65, tiembla=2, sangrado=1.4, borde=.15)
    yy = np.mgrid[0:H, 0:W][0]
    L.mancha((yy > hz).astype(np.float32), (.56, .40, .60), .55, tiembla=0, borde=0, varia=.4)
    L.reserva(np.exp(-((yy - hz) / 26) ** 2).astype(np.float32), .8, color=(1, .92, .84), tiembla=0, sangrado=6)
    r = np.random.default_rng(8)
    t = [(r.uniform(0, W), hz + (k := r.uniform(0, 1) ** 1.2) * (H - hz), (90 + 300 * k) * r.uniform(.5, 1), 2.5 + 4 * k, 0) for _ in range(90)]
    L.mancha(L.toques(t[:55]), (.44, .30, .52), .45, tiembla=2, sangrado=1.4, borde=.1)
    L.reserva(L.toques(t[55:]), .55, color=(1, .88, .72), sangrado=1.2)
    isla = f'M150,{.93*H} C300,{.86*H} 520,{.835*H} 800,{.835*H} L1240,{.835*H} C1520,{.838*H} 1720,{.87*H} 1860,{.94*H} C1700,{1.0*H} 1400,{.985*H} 1000,{.99*H} C600,{.99*H} 330,{1.0*H} 150,{.93*H} Z'
    L.reserva(L.relleno(isla), .85, tiembla=4); L.mancha(L.relleno(isla), (.74, .54, .40), 1, tiembla=4, borde=.6)
    L.mancha(L.relleno(isla), (.46, .32, .42), 1, tiembla=5, sangrado=9, borde=0, grad=L.vert((.84, 0), (1, 1.3)))
    for cx in (700, 1330): L.mancha(L.relleno(elipse(cx, .915 * H, 210, 15)), (.32, .20, .30), 1.1, tiembla=2, sangrado=7, borde=0)
    s = 1.12
    poeta(L, mat(480, .918 * H - 400 * s, s), s, piel=(.56, .38, .30), piel2=(.40, .24, .20), tela=(.94, .84, .66), tela2=(.70, .54, .42), escribe=False)
    ganesha(L, mat(1530, .918 * H - 400 * s, s, espejo=True), s)
    # pila de hojas ya escritas
    for i in range(7):
        q = r.normal(0, 9); y = .93 * H - i * 9
        h = f'M{940+q},{y} L{1090+q},{y-3} L{1091+q},{y+6} L{941+q},{y+9} Z'
        L.reserva(L.relleno(h), .95, tiembla=.4); L.mancha(L.relleno(h), (.84, .68, .38), 1.1, tiembla=.4, sangrado=.4, borde=.7, ancho_borde=3)
    L.mancha(juncos(L, [(150, 420, .92 * H, .99 * H, 40), (1640, 1850, .92 * H, .99 * H, 34)], 6, 170, 4), (.42, .28, .38), .95, tiembla=1.2, sangrado=.6, borde=.2)
    L.guardar(os.path.join(SAL, 'dictado.webp'), 80)


def gracias():
    """El mismo río, más tarde. El poeta ya no está; quedan las hojas."""
    W, H = 2000, 1300; L = Lienzo(W, H, 83); hz = .70 * H
    L.mancha(L.todo(), (.98, .74, .50), 1, borde=0, varia=.35, grad=L.vert((0, .25), (.4, .5), (.7, .95), (.72, .5), (1, .2)))
    L.mancha(L.todo(), (.50, .74, .76), 1, borde=0, varia=.4, grad=L.vert((0, .55), (.35, .22), (.6, .02), (.7, .0), (.75, .4), (1, .85)))
    L.reserva(L.halo(1000, hz * .92, 800, 1.4), .75, color=(1, .97, .86))
    L.mancha(cresta(L, hz * .90, 30, 420, 3, 220), (.68, .74, .78), .6, tiembla=1.5, sangrado=1.5, borde=.1)
    L.mancha(bosque(L, hz + 3, 100, 60, 8), (.48, .64, .62), .6, tiembla=2, sangrado=1.4, borde=.15)
    yy = np.mgrid[0:H, 0:W][0]
    L.reserva(np.exp(-((yy - hz) / 26) ** 2).astype(np.float32), .8, color=(1, .96, .88), tiembla=0, sangrado=6)
    r = np.random.default_rng(8)
    t = [(r.uniform(0, W), hz + (k := r.uniform(0, 1) ** 1.2) * (H - hz), (90 + 300 * k) * r.uniform(.5, 1), 2.5 + 4 * k, 0) for _ in range(90)]
    L.mancha(L.toques(t[:50]), (.40, .62, .64), .45, tiembla=2, sangrado=1.4, borde=.1)
    L.reserva(L.toques(t[50:]), .6, color=(1, .95, .84), sangrado=1.2)
    o = f'M0,{.845*H} C260,{.835*H} 560,{.86*H} 800,{.91*H} C920,{.94*H} 940,{.98*H} 900,{1.02*H} L0,{1.02*H} Z'
    L.reserva(L.relleno(o), .8, tiembla=4); L.mancha(L.relleno(o), (.66, .64, .38), 1, tiembla=4, borde=.5, varia=.4)
    L.mancha(L.relleno(o), (.40, .44, .30), .8, tiembla=6, sangrado=9, borde=0, grad=L.vert((.84, 0), (1, 1.2)))
    L.mancha(L.relleno(elipse(600, .935 * H, 170, 12)), (.34, .34, .28), 1., tiembla=2, sangrado=6, borde=0)
    for i in range(9):
        q = r.normal(0, 8); y = .925 * H - i * 9
        h = f'M{470+q},{y} L{730+q},{y-4} L{731+q},{y+5} L{471+q},{y+9} Z'
        L.reserva(L.relleno(h), .95, tiembla=.4); L.mancha(L.relleno(h), (.84, .68, .38), 1.1, tiembla=.4, sangrado=.4, borde=.7, ancho_borde=3)
    L.mancha(L.trazo('M560,1190 L560,1112', 'M642,1190 L642,1110', g=5), (.70, .20, .14), 1.4, tiembla=.6, sangrado=.5, borde=0)
    h = L.trazo(*[(f'M{x},{y} Q{x+r.normal(0,4)},{y-14} {x+r.normal(0,12)},{y-r.uniform(14,34)}', 2.4) for x, y in zip(r.uniform(0, 900, 240), r.uniform(.87, 1.02, 240) * H) if not (430 < x < 770 and y < .97 * H)]) * L.relleno(o)
    L.mancha(h, (.34, .44, .28), .8, tiembla=1, sangrado=.5, borde=0)
    L.mancha(juncos(L, [(0, 200, .98 * H, 1.05 * H, 34), (760, 930, .95 * H, 1.04 * H, 36), (W - 160, W, .97 * H, 1.05 * H, 30)], 5, 170, 4), (.28, .42, .34), .95, tiembla=1, sangrado=.5, borde=.2)
    L.guardar(os.path.join(SAL, 'gracias.webp'), 80)


def miniatura(n):
    """Las siete escenas del poema. Van sobre blanco: el CSS las multiplica sobre la hoja de palma."""
    W, H = 900, 420; L = Lienzo(W, H, 100 + n, papel=(1, 1, 1)); r = np.random.default_rng(n)
    ORO, ROJO, VERDE, AZUL = (.93, .66, .22), (.84, .28, .20), (.40, .56, .38), (.34, .52, .62)
    b = dict(tiembla=1.2, sangrado=.6, borde=.5)
    linea = lambda *f, g=2, c=SEPIA, d=1.: L.mancha(L.trazo(*f, g=g), c, d, tiembla=.6, sangrado=.4, borde=0)

    def lavado(c, d, cx=450, cy=230, rx=430, ry=190):
        yy, xx = np.mgrid[0:H, 0:W]
        L.mancha(np.clip(1.15 - np.hypot((xx - cx) / rx, (yy - cy) / ry) + .12 * L.nube, 0, 1).astype(np.float32), c, d, tiembla=2, sangrado=6, borde=0)

    if n == 1:      # el arco de Shiva, partido
        lavado((.96, .72, .52), .7)
        L.mancha(L.trazo(('M150,330 C190,210 270,140 410,138', 30)), (.58, .34, .22), 1.3, **b)
        L.mancha(L.trazo(('M492,150 C630,140 720,210 752,330', 30)), (.58, .34, .22), 1.3, **b)
        L.mancha(L.relleno('M396,122 L424,128 L412,140 L430,150 L398,156 Z', 'M508,132 L480,140 L494,150 L474,162 L510,168 Z'), (.58, .34, .22), 1.5, **b)
        for x, y, a in ((196, 246, 0), (262, 184, 0), (640, 180, 0), (706, 246, 0)): L.mancha(L.relleno(elipse(x, y, 17, 17)), ORO, 1.3, **b)
        linea('M150,330 C220,380 300,300 380,360', 'M752,330 C690,390 620,310 540,372', g=3.4)
        t = [(r.uniform(180, 740), r.uniform(60, 380), r.uniform(14, 24), r.uniform(6, 10), r.uniform(0, 180)) for _ in range(46)]
        L.mancha(L.toques(t[:26]), ROJO, .9, **b); L.mancha(L.toques(t[26:]), ORO, 1., **b)
    elif n == 2:    # las sandalias en el trono
        lavado((.80, .76, .88), .7)
        L.mancha(L.relleno('M290,300 C300,270 600,270 610,300 L600,340 C520,352 380,352 300,340 Z'), ROJO, 1.2, **b)
        L.mancha(L.relleno('M310,340 L340,346 L330,400 L304,400 Z', 'M590,340 L560,346 L570,400 L596,400 Z', 'M300,336 C400,356 500,356 600,336 L602,352 C500,372 400,372 298,352 Z'), ORO, 1.4, **b)
        L.mancha(L.trazo('M450,132 L450,60', g=9), ORO, 1.5, **b)
        L.mancha(L.relleno('M286,118 C310,40 590,40 614,118 C560,100 520,102 450,104 C380,102 340,100 286,118 Z'), ROJO, 1.2, **b)
        linea('M450,48 C400,56 372,80 366,104', 'M450,48 C500,56 528,80 534,104', g=2.4)
        L.mancha(L.toques([(296 + i * 34, 124 - 8 * np.sin(i * 3.14 / 9), 20, 7, 90) for i in range(10)]), ORO, 1.4, **b)
        L.reserva(L.halo(450, 236, 190, 1.2), .8, color=(1, 1, 1))
        for q, esp in ((mat(395, 218, 1.05, rot=-7), False), (mat(505, 218, 1.05, espejo=True, rot=7), True)):
            suela = 'M-6,-64 C18,-70 36,-52 36,-28 C36,-6 24,6 24,24 C26,46 18,64 0,66 C-20,66 -28,46 -24,26 C-20,4 -32,-10 -32,-30 C-32,-50 -22,-62 -6,-64 Z'
            k = L.relleno(suela, m=q); L.reserva(k, .95); L.mancha(k, (.70, .40, .20), 1.2, **b)
            L.mancha(L.relleno(elipse(4, -36, 9, 9), m=q), ORO, 1.8, **b)
            L.mancha(L.trazo('M-2,-54 C16,-58 26,-46 26,-28 C26,-8 14,4 14,24 C14,42 10,54 0,56 C-12,54 -16,42 -14,26 C-10,6 -22,-10 -22,-30 C-22,-44 -14,-53 -2,-54', g=2.4, m=q), ORO, 1.3, tiembla=.6, sangrado=.4, borde=0)
    elif n == 3:    # el ciervo de oro
        lavado((.70, .82, .62), .8)
        for x, g in ((120, 26), (205, 16), (700, 20), (790, 30)): L.mancha(L.trazo(f'M{x},400 C{x+8},280 {x-10},160 {x+6},10', g=g), (.56, .50, .40), .9, **b)
        t = [(r.uniform(40, 860), abs(r.normal(20, 46)), r.uniform(24, 46), r.uniform(8, 15), r.uniform(0, 180)) for _ in range(120)]
        L.mancha(L.toques(t), VERDE, .9, **b)
        c = 'M300,238 C320,206 400,214 470,216 C510,214 530,190 540,160 C536,146 548,132 566,134 C584,138 598,146 612,158 C616,166 606,172 594,170 C580,172 572,178 568,196 C562,230 548,254 524,262 C560,268 604,262 640,290 C632,294 600,284 566,286 C530,288 504,276 486,264 C440,270 392,268 360,262 C330,276 292,290 262,330 C254,342 240,352 226,356 C236,330 254,298 282,270 C276,262 288,250 300,238 Z'
        L.mancha(L.relleno(c), ORO, 1.6, **b)
        L.mancha(L.trazo('M346,262 C310,300 296,330 262,372', 'M520,262 C556,284 580,300 620,300', g=11), ORO, 1.6, **b)
        linea('M556,136 C548,110 556,86 540,60', 'M552,104 C566,92 570,78 568,62', 'M564,134 C570,108 590,96 590,70', 'M574,112 C590,108 602,98 606,86', g=6, c=(.50, .30, .16), d=1.4)
        L.mancha(L.toques([(r.uniform(330, 520), r.uniform(222, 256), 11, 9, 0) for _ in range(26)]), (.78, .34, .14), 1.1, tiembla=.4, sangrado=.4)
        L.mancha(L.relleno('M548,142 C534,136 520,138 512,146 C522,156 538,154 548,150 Z'), ORO, 1.6, **b); L.mancha(L.relleno(elipse(576, 148, 3.6, 3.6)), TINTA, 2.5, tiembla=0)
    elif n == 4:    # los monos en la montaña
        lavado((.92, .76, .66), .8)
        L.mancha(L.relleno('M60,400 C140,300 220,250 300,190 C350,150 380,150 420,196 C470,230 520,170 570,110 C610,70 650,90 690,160 C740,240 800,320 850,400 Z'), (.66, .60, .62), 1., tiembla=5, sangrado=1, borde=.5, varia=.4)
        L.mancha(L.relleno('M330,170 C340,260 280,330 260,400 L60,400 C140,300 220,250 300,190 Z', 'M610,84 C620,200 570,300 560,400 L420,400 C440,300 520,190 570,110 Z'), (.46, .42, .50), .7, tiembla=6, sangrado=5, borde=0)
        def mono(x, y, s, esp):
            m = mat(x, y, s, espejo=esp); M = (.60, .38, .22)
            L.mancha(L.trazo('M-20,-14 C-70,-10 -84,-60 -56,-92 C-44,-104 -30,-94 -38,-84', g=8, m=m), M, 1.4, **b)
            q = L.relleno('M-26,0 C-36,-34 -26,-72 0,-76 C26,-72 32,-34 26,0 Z', elipse(4, -94, 23, 22), 'M4,-2 C22,-40 40,-40 46,-6 L52,0 L4,0 Z', m=m)
            L.reserva(q, .9); L.mancha(q, M, 1.3, **b)
            L.mancha(L.relleno('M8,-108 C24,-112 34,-96 28,-82 C20,-74 8,-78 6,-88 Z', elipse(-18, -96, 7, 8), m=m), (.90, .62, .46), .9, **b)
            L.mancha(L.relleno(elipse(16, -97, 2.6, 2.6), elipse(26, -96, 2.2, 2.6), m=m), TINTA, 2.4, tiembla=0)
            L.mancha(L.trazo('M14,-84 C18,-81 23,-81 27,-84', g=2, m=m), TINTA, 1.3, tiembla=0)
        mono(360, 170, 1.0, False); mono(622, 96, .78, True); mono(500, 256, .92, True); mono(222, 262, .86, False)
    elif n == 5:    # Hanuman cruza el mar de un salto
        lavado((.98, .74, .48), .8, cy=150)
        for i in range(5):
            y = 316 + i * 24
            L.mancha(L.trazo(*[f'M{x},{y+8} Q{x+44},{y-16} {x+88},{y+8}' for x in range(20 + (i % 2) * 44, 860, 88)], g=9), AZUL, .8 + i * .14, **b)
        P, m = (.76, .42, .26), mat(0, 0, 1)
        L.mancha(L.trazo('M330,196 C250,190 200,130 236,80 C256,56 288,72 274,96', g=11), P, 1.4, **b)
        q = L.relleno('M330,176 C380,150 460,140 520,140 C540,150 540,180 516,190 C460,204 380,220 330,214 Z', 'M340,180 C300,186 250,212 206,250 C200,262 216,266 228,258 C262,238 306,222 344,212 Z', 'M350,196 C320,222 300,252 268,282 C262,294 278,296 290,288 C322,262 346,240 376,212 Z',
                      'M510,146 C560,130 610,120 656,96 C670,92 674,106 662,112 C616,138 566,156 520,170 Z', 'M508,164 C552,174 590,176 634,164 C646,162 648,176 636,180 C592,194 548,194 506,188 Z', elipse(546, 126, 30, 28))
        L.reserva(q, .9); L.mancha(q, P, 1.2, **b)
        L.mancha(L.relleno('M340,172 C360,162 384,156 402,154 L410,206 C388,214 360,220 338,216 Z', 'M400,156 C360,120 330,110 286,118 C320,130 350,150 372,170 Z'), ROJO, 1.2, **b)
        L.mancha(L.relleno('M522,108 C526,84 546,70 556,58 C566,74 578,92 574,108 C558,98 540,98 522,108 Z'), ORO, 1.6, **b)
        L.mancha(L.relleno(elipse(562, 122, 3, 3)), TINTA, 2.4, tiembla=0); linea('M560,140 C566,143 571,142 575,138', 'M555,113 C560,110 566,110 570,113', c=TINTA)
        L.mancha(L.relleno('M572,124 C584,124 586,138 576,144 C566,142 564,130 572,124 Z'), (.92, .6, .44), .6, **b)
    elif n == 6:    # el puente hacia Lanka
        lavado((.76, .84, .86), .9)
        L.mancha(L.relleno('M560,330 C590,280 640,262 700,262 C780,262 830,290 860,330 Z'), VERDE, 1.2, **b)
        for x, h, w in ((632, 120, 40), (694, 200, 54), (760, 140, 42), (806, 90, 34)):
            L.mancha(L.relleno(f'M{x-w/2},{300} L{x-w*.42},{300-h*.62} C{x-w*.6},{300-h*.8} {x-w*.1},{300-h*.86} {x},{300-h} C{x+w*.1},{300-h*.86} {x+w*.6},{300-h*.8} {x+w*.42},{300-h*.62} L{x+w/2},{300} Z'), ORO, 1.5, **b)
            linea(f'M{x-w*.42},{300-h*.6} L{x+w*.42},{300-h*.6}', f'M{x-w*.44},{300-h*.35} L{x+w*.44},{300-h*.35}', g=3); L.mancha(L.relleno(elipse(x, 300 - h * .16, w * .14, h * .11)), SEPIA, 1.2, **b)
        for i in range(4):
            y = 338 + i * 22
            L.mancha(L.trazo(*[f'M{x},{y+6} Q{x+40},{y-13} {x+80},{y+6}' for x in range(20 + (i % 2) * 40, 860, 80)], g=8), AZUL, .8 + i * .12, **b)
        for i in range(17):
            x = 60 + i * 32; y = 342 - 40 * np.sin((x - 60) / 560 * 3.14) - (x - 60) * .03
            for k in range(2):
                q = L.relleno([(x + np.cos(a) * r.uniform(16, 21), y + k * 19 + np.sin(a) * r.uniform(10, 14)) for a in np.linspace(0, 6.28, 8)[:-1]])
                L.reserva(q, .9); L.mancha(q, ((.66, .58, .52), (.56, .52, .54), (.74, .62, .50))[i % 3], 1.1, **b)
    else:           # los gemelos cantan
        lavado((.98, .78, .50), .8)
        L.mancha(L.relleno('M150,392 C300,372 600,372 750,392 C700,410 220,410 150,392 Z'), (.60, .42, .34), 1., **b)
        nino(L, mat(180, 14, .94), .94, vina=True); nino(L, mat(740, 14, .94, espejo=True), .94, tela=(.95, .74, .32))
        for x, y in ((450, 96), (500, 62), (408, 52), (470, 24)): L.mancha(L.toques([(x, y, 30, 12, r.uniform(-30, 30))]), ROJO, 1., **b)
    L.guardar(os.path.join(SAL, f'libro-{n}.webp'), 80)


ESCENAS = {
    'amanecer': lambda: amanecer(2200, 1300, False, 'amanecer.webp'),
    'amanecer-v': lambda: amanecer(1000, 1900, True, 'amanecer-v.webp'),
    'hormiguero': lambda: hormiguero(False, 'hormiguero.webp'),
    'hormiguero-despues': lambda: hormiguero(True, 'hormiguero-despues.webp'),
    'lamento': lamento, 'noche': noche, 'dictado': dictado, 'gracias': gracias,
    **{f'libro-{n}': (lambda n=n: miniatura(n)) for n in range(1, 8)},
}

if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True)
    for n in (sys.argv[1:] or ESCENAS): ESCENAS[n](); print(n)
