#!/usr/bin/env python3
"""Game of Life 96x52 (Torus) auf VIER gekoppelten Hyper-Prozessoren. Braucht gol_generator.py im selben Ordner.
Jeder Prozessor rechnet 24 Spalten; eine Spalte = eine 52-Bit-Zahl. Aufruf: python gol4_generator.py"""
import base64, os, struct, zlib
from gol_generator import GUN, PULSAR, GLIDER, LWSS, MWSS, HWSS, eater, cfg, utf, proc, LIVE, DEAD, FRAME, TEMPO, resolve
W, H, N, B = 96, 52, 4, 52              # Breite, Hoehe, Prozessoren, Bits je Spalte
R = W // N; M = 2**B - 1
rot = lambda p: '\n'.join(r[::-1] for r in p.split('\n')[::-1])
def norm(p):
    r = p.split('\n'); w = max(map(len, r)); return '\n'.join(x.ljust(w, '.') for x in r)
GUN, EAT = norm(GUN), eater()
GAL = "OOOOOO.OO\nOOOOOO.OO\n.......OO\nOO.....OO\nOO.....OO\nOO.....OO\nOO.......\nOO.OOOOOO\nOO.OOOOOO"
F8 = "OOO...\nOOO...\nOOO...\n...OOO\n...OOO\n...OOO"
def two_guns():                         # zweite Kanone = erste um 180 Grad gedreht
    a = [(GUN, 3, 2), (EAT, 45, 31)]
    return a + [(rot(p), W - x - len(p.split('\n')[0]), H - y - len(p.split('\n'))) for p, x, y in a]
PATTERNS = [
    ("Gleiter", [(GLIDER, x + 8 * (j % 2), y) for j, y in enumerate((3, 16, 29, 42)) for x in (4, 20, 36, 52, 68, 84)]),
    ("Raumschiffe", [(LWSS, 8, 3), (MWSS, 30, 6), (HWSS, 60, 3), (LWSS, 50, 17), (HWSS, 12, 20), (MWSS, 78, 19), (LWSS, 30, 34), (MWSS, 8, 41), (HWSS, 55, 33), (LWSS, 80, 42)]),
    ("Gleiterkanonen", two_guns()),
    ("Pulsare", [(PULSAR, x, y) for y in (7, 32) for x in (5, 29, 53, 77)]),
    ("Pentadekathlon", [("O" * 10, x, y) for y in (8, 25, 42) for x in (7, 31, 55, 79)]),
    ("Koks Galaxie", [(GAL, x, y) for y in (8, 35) for x in (8, 32, 56, 80)]),
    ("Achter", [(F8, x, y) for y in (6, 23, 40) for x in (9, 33, 57, 81)]),
    ("R-Pentomino", [(".OO\nOO.\n.O.", 46, 25)]),
    ("Eichel", [(".O.....\n...O...\nOO..OOO", 44, 25)]),
    ("Die-hard", [("......O.\nOO......\n.O...OOO", 44, 24)]),
]
NAMES = ["Zufall"] + [n for n, _ in PATTERNS]; K = len(NAMES); ZERO = K + 1; SHOW = K + 2; SCREEN = K + 3

def columns(parts):                     # Bit 0 = unterste Zelle
    c = [0] * W
    for p, ox, oy in parts:
        for y, row in enumerate(p.split('\n')):
            for x, ch in enumerate(row):
                if ch == 'O': c[(x + ox) % W] |= 1 << (H - 1 - (y + oy) % H)
    return c
def encode(cols):                       # leere Spalte '.', sonst 13 Buchstaben A..P, hoechste zuerst
    return ''.join('.' if c == 0 else ''.join(chr(65 + (c >> s & 15)) for s in range(B - 4, -1, -4)) for c in cols)

def code(i):
    """processor1 = linker, processor2 = rechter Nachbar, processor3 = gegenueber. i=0 gibt den Takt an."""
    o = []; a = o.append
    def many(t):
        for l in t.strip().split('\n'): a(l.strip())
    boss = {1: "processor1", 2: "processor3", 3: "processor2"}.get(i)
    a(f"# Conways Game of Life, {W}x{H}, Torus, vier Hyper-Prozessoren (Mindustry v8)")
    a(f"# Prozessor {i+1} von {N}: Spalten {i*R} bis {i*R+R-1}. Aufgabe: " + ("Takt", "Schalter", "Anzeige von Name und Generation", "Bildschirm einrichten")[i])
    if i == 0:
        a("# TEMPO = Mindestabstand zweier Generationen in Ticks (60 = 1 pro Sekunde)"); a(f"set TEMPO {TEMPO}")
    a("op sub BASE 2 0.0000000000001")
    if i == 0:
        many(f"""op floor go @tick 0
        set last 1
        set cmd {ZERO}
        jump adv always
        # --- warten, bis alle fertig sind; dann naechsten Schritt ansagen
        main:
        read q processor1 "done"
        jump main notEqual q go
        read q processor2 "done"
        jump main notEqual q go
        read q processor3 "done"
        jump main notEqual q go
        jump screen equal cmd {ZERO}
        jump begin equal cmd {SCREEN}
        sensor e display1 @bufferSize
        jump main greaterThan e 0
        read w processor2 "want"
        jump choose notEqual w 0
        read q processor2 "pause"
        jump run equal q 0
        # Pause: fertige Generation noch zeigen, dann warten
        jump main equal cmd {SHOW}
        set cmd {SHOW}
        jump adv always
        run:
        jump main lessThan @tick next
        # Display neu gebaut oder Spielstand geladen: Muster neu starten
        sensor e display1 @operations
        op lessThan q e ops
        set ops e
        set w last
        jump choose notEqual q 0
        op add next @tick TEMPO
        set cmd 0
        jump adv always
        choose:
        set last w
        set cmd {ZERO}
        jump adv always
        screen:
        set cmd {SCREEN}
        jump adv always
        begin:
        set cmd last
        adv:
        op add due @tick 1
        op add go go 1
        set g go""")
    else:
        a("main:")
        if i == 1:
            for k in range(K):
                a(f"sensor e switch{k+1} @enabled"); a(f"select want notEqual e 0 {k+1} want")
                if k in (3, 7): a(f'read q {boss} "go"'); a("jump got notEqual q g")     # Takt nicht verpassen
            many(f"""jump nosel equal want 0
            op sub l want 1
            getlink b l
            control enabled b 0 0 0 0
            nosel:
            sensor pause switch{K+1} @enabled""")
        many(f"""read q {boss} "go"
        jump main equal q g
        got:
        set g q
        read cmd {boss} "cmd"
        read due {boss} "due" """)
        if i == 1: many(f"""jump keep notEqual cmd {ZERO}
            # nur den gerade erledigten Wunsch loeschen, neuere Klicks behalten
            read q {boss} "last"
            jump keep notEqual q want
            set want 0
            keep:""")
    many(f"""# --- alle vier zeigen ihre fertigen Streifen im selben Tick
    show:
    jump show lessThan @tick due
    drawflush display1
    draw col {LIVE} 0 0 0 0 0
    set ent &paintL
    set cnt 1
    jump phaseA equal cmd 0""")
    if i == 3: a(f"jump screen equal cmd {SCREEN}")
    a(f"jump finish greaterThanEq cmd {SHOW}")
    # --- Laden
    a("# --- Muster laden"); a("set P 0")
    if i == 2: a("set gen -1"); a(f'set NAME "{NAMES[0]}\\nGeneration "')
    for k in range(2, K + 1):
        a(f'select P equal cmd {k} "{encode(columns(PATTERNS[k-2][1])[i*R:i*R+R])}" P')
        if i == 2: a(f'select NAME equal cmd {k} "{NAMES[k-1]}\\nGeneration " NAME')
    many(f"""set y 0
    read c P 0
    set p 1
    row:
    set t 0
    jump put equal cmd {ZERO}
    jump rnd equal cmd 1
    jump dot equal c 46
    set t 1
    char:
    op sub c c 65
    op mul t t 16
    op add t t c
    read c P p
    op add p p 1
    jump char lessThan t {2**B}
    op sub t t {2**B}
    jump put always
    dot:
    read c P p
    op add p p 1
    jump put always
    rnd:
    op rand a {2**B} 0
    op rand b {2**B} 0
    op rand t {2**B} 0
    op or a a b
    op and t t a
    put:
    op mul j y 2
    op add y y 1
    op add @counter @counter j""")
    for y in range(R): a(f"op xor D{y} t r{y}"); a("jump row always" if y < R - 1 else "jump phaseA always")
    # --- Zeichnen
    a("# --- Spalte zeichnen: v = neu lebend, w = gestorben. ent merkt sich die aktuelle Farbe, spart Farbwechsel")
    a("paint:"); a("set @counter ent")
    for me, l1, l2, col, other in (("paintL", "v", "w", DEAD, "paintD"), ("paintD", "w", "v", LIVE, "paintL")):
        a(f"{me}:")
        for k, l in enumerate((l1, l2)):
            if k: a(f"{me}m:"); a(f"jump paintE equal {l} 0"); a(f"draw col {col} 0 0 0 0 0")
            else: a(f"jump {me}m equal {l} 0")
            a(f"{me}{l}:"); a(f"op logn x {l} BASE"); a("op shl b 1 x"); a(f"op sub {l} {l} b")
            a("draw rect y x 1 1 0 0"); a("op add cnt cnt 1"); a(f"jump {me}{l} greaterThan {l} 0")
        a(f"set ent &{other}")
        if me == "paintL": a("jump paintE always")
    a("# Zeichenpuffer fasst 256 Befehle: nur wenn er fast voll ist, vorzeitig abschicken")
    a("paintE:"); a("op add cnt cnt 1"); a("jump paintR lessThan cnt 215"); a("full:"); a("sensor e display1 @bufferSize"); a("jump full greaterThan e 0")
    a("drawflush display1"); a(f"draw col {LIVE} 0 0 0 0 0"); a("set ent &paintL"); a("set cnt 1"); a("paintR:")
    a("set @counter ret")
    if i == 3: many(f"""# --- Bildschirm einrichten: groesste ganze Zellgroesse, zentriert
        screen:
        sensor e display1 @bufferSize
        jump screen greaterThan e 100
        sensor dw display1 @displayWidth
        sensor dh display1 @displayHeight
        op idiv a dw {W}
        op idiv b dh {H}
        op min s a b
        op idiv a dw 2
        op idiv b dh 2
        op add s s 0.01
        draw reset 0 0 0 0 0 0
        draw clear {FRAME[0]} {FRAME[1]} {FRAME[2]} 0 0 0
        draw translate a b 0 0 0 0
        draw scale s s 0 0 0 0
        draw translate {-W//2} {-H//2} 0 0 0 0
        draw col {DEAD} 0 0 0 0 0
        draw rect 0 0 {W} {H} 0 0
        drawflush display1
        jump finish always""")
    # --- Phase A
    a("# --- Phase A: Aenderungen uebernehmen, zeichnen, Teilsummen bilden"); a("phaseA:"); a("set CH 0")
    for y in range(R):
        D, r = f"D{y}", f"r{y}"
        many(f"""jump a{y}x equal {D} 0
        op and w {D} {r}
        op xor {r} {r} {D}
        op and v {D} {r}
        op or CH CH {1<<y}
        op add L {r} {r}
        op mod L L {M}
        op mul Q {r} {2**(B-1)}
        op mod Q Q {M}
        op xor m{y} L Q
        op and n{y} L Q
        op xor s{y} m{y} {r}
        op and t m{y} {r}
        op or c{y} n{y} t
        set y {i*R+y}
        op add ret @counter 1
        jump paint always
        a{y}x:""")
    # --- Randaustausch
    many(f"""# --- Rand mit den Nachbarn austauschen
    set ready g
    w1:
    read q processor1 "ready"
    jump w1 lessThan q g
    w2:
    read q processor2 "ready"
    jump w2 lessThan q g
    read sp processor1 "s{R-1}"
    read cp processor1 "c{R-1}"
    read hp processor1 "CH"
    read sn processor2 "s0"
    read cn processor2 "c0"
    read hn processor2 "CH" """)
    if i == 2: many("""# Generation zaehlt nur, solange sich irgendwo etwas aendert
        w3:
        read q processor3 "ready"
        jump w3 lessThan q g
        read e processor3 "CH"
        op or e e CH
        op or e e hp
        op or e e hn
        op notEqual e e 0
        op add gen gen e
        print NAME
        print gen
        printflush message1""")
    # --- Phase B
    a("# --- Phase B: naechste Generation, 52 Zellen gleichzeitig")
    for y in range(R):
        if y % 2 == 0:
            a(f"op and e CH {sum(1 << (y+d) for d in (-1,0,1,2) if 0 <= y+d < R)}")
            if y == 0: a(f"op and q hp {1<<(R-1)}"); a("op or e e q")
            if y == R - 2: a("op and q hn 1"); a("op or e e q")
            a(f"jump b{y+2} equal e 0")
        u = "p" if y == 0 else y - 1; d = "n" if y == R - 1 else y + 1
        for l in (f"xor x s{u} s{d}", f"xor o x m{y}", f"and k s{u} s{d}", f"and x x m{y}", "or k k x",
                  f"or A c{u} c{d}", f"xor p c{u} c{d}", f"or C n{y} k", f"xor q n{y} k", "xor A A C", "or p p q",
                  "and A A p", f"or o o r{y}", "and A A o", f"xor D{y} A r{y}"): a("op " + l)
        if y % 2: a(f"b{y+1}:")
    a("finish:"); a("set done g"); a("jump main always")
    return resolve(o)

def schematic(srcs, sandbox, items):
    """Bedienfeld unten links, 13x7-Kachelwand darueber, rechts Prozessoren um eine Kuehlleitung, Dome darunter."""
    P = [(14, 8), (18, 8), (18, 5), (14, 5)]; BL = []; sw = []
    for k, n in enumerate(NAMES + ["Pause"]):
        x, y = (k % 4) * 3, 2 - k // 4
        BL += [("switch", x, y, False), ("message", x + 1, y, n)]; sw.append((x, y))
    BL += [("tile-logic-display", x, y + 3, None) for x in range(13) for y in range(7)]
    BL += [("message", 12, 2, ""), ("overdrive-dome", 14, 2, None)] + [("liquid-router", 16, y, None) for y in range(4, 10)]
    for i, (px, py) in enumerate(P):
        L = [(f"switch{k+1}", x, y) for k, (x, y) in enumerate(sw)] if i == 1 else []
        L += [("processor1", *P[i-1]), ("processor2", *P[(i+1) % 4]), ("processor3", *P[(i+2) % 4]), ("display1", 0, 3)]
        if i == 2: L.append(("message1", 12, 2))
        BL.append(("hyper-processor", px, py, proc(srcs[i], [(n, x - px, y - py) for n, x, y in L])))
    if sandbox: BL += [("item-source", 16, 1, (0, items['phase'])), ("item-source", 16, 2, (0, items['silicon'])),
                       ("liquid-source", 16, 10, (4, items['cryo'])), ("power-source", 17, 2, [(-3, 0)])]
    kinds = list(dict.fromkeys(b[0] for b in BL))
    tags = (("name", f"Game of Life {W}x{H} 4 Prozessoren" + (" (Sandbox)" if sandbox else "")), ("labels", "[]"),
            ("description", "Vier gekoppelte Hyper-Prozessoren, Torus. Schalter anklicken startet das Muster. " +
             ("Mit unendlichen Quellen zum Testen." if sandbox else "Kryoflüssigkeit oben in die Leitung zwischen den Prozessoren; Dome: Strom, Phasengewebe, Silizium.")))
    out = struct.pack('>hh', 20, 11 if sandbox else 10) + bytes([len(tags)]) + b''.join(utf(k) + utf(v) for k, v in tags)
    out += bytes([len(kinds)]) + b''.join(utf(k) for k in kinds) + struct.pack('>i', len(BL))
    for k, x, y, c in BL: out += bytes([kinds.index(k)]) + struct.pack('>i', (x << 16) | y) + cfg(c) + b'\0'
    return b'msch\x01' + zlib.compress(out, 9)

if __name__ == '__main__':
    os.makedirs('ausgabe', exist_ok=True); srcs = []
    for i in range(N):
        s, n = code(i); srcs.append(s); print(f"Prozessor {i+1}: {n} Befehle, {len(s.encode())} Bytes"); assert n <= 1000
        open(f'ausgabe/gol4_prozessor{i+1}.mlog', 'w', encoding='utf8', newline='\n').write(s)
    for f, sb in (("GoL4_Kachelwand", 0), ("GoL4_Kachelwand_Sandbox", 1)):
        b = schematic(srcs, sb, dict(phase=11, silicon=9, cryo=3))
        open(f'ausgabe/{f}.msch', 'wb').write(b); open(f'ausgabe/{f}.txt', 'w').write(base64.b64encode(b).decode())
