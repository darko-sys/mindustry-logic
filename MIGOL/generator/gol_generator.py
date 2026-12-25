#!/usr/bin/env python3
"""Erzeugt mlog-Code und Mindustry-Schematics fuer Conways Game of Life (48x24, Torus, 1 Hyper-Prozessor).
Aufruf:  python gol_generator.py      -> schreibt nach ./ausgabe
Eigene Muster: unten in PATTERNS eintragen (O = lebt)."""
import base64, os, re, struct, zlib
W, H = 48, 24
M = 2**W - 1
TEMPO = 6                       # Mindestabstand zweier Generationen in Ticks (6 = hoechstens 10/s)
LIVE, DEAD, FRAME = '%ffd37fff', '%1c1e26ff', (10, 10, 14)

GUN = """........................O...........
......................O.O...........
............OO......OO............OO
...........O...O....OO............OO
OO........O.....O...OO..............
OO........O...O.OO....O.O...........
..........O.....O.......O...........
...........O...O....................
............OO......................"""
PULSAR = """..OOO...OOO..
.............
O....O.O....O
O....O.O....O
O....O.O....O
..OOO...OOO..
.............
..OOO...OOO..
O....O.O....O
O....O.O....O
O....O.O....O
.............
..OOO...OOO.."""
GLIDER, LWSS = ".O.\n..O\nOOO", ".O..O\nO....\nO...O\nOOOO."
MWSS, HWSS = "...O..\n.O...O\nO.....\nO....O\nOOOOO.", "...OO..\n.O....O\nO......\nO.....O\nOOOOOO."
EATER = "@EATER@"
# Name -> Liste (Muster, x, y); y zaehlt von oben
PATTERNS = [
    ("Gleiter", [(GLIDER, 4, 2), (GLIDER, 20, 2), (GLIDER, 36, 2), (GLIDER, 12, 14), (GLIDER, 28, 14)]),
    ("Raumschiffe", [(LWSS, 6, 1), (MWSS, 26, 9), (HWSS, 8, 17)]),
    ("Gleiterkanone", [(GUN, 3, 1), (EATER, 32, 17)]),
    ("Pulsare", [(PULSAR, 5, 5), (PULSAR, 29, 5)]),
    ("Pentadekathlon", [("OOOOOOOOOO", 7, 11), ("OOOOOOOOOO", 31, 11)]),
    ("Koks Galaxie", [("OOOOOO.OO\nOOOOOO.OO\n.......OO\nOO.....OO\nOO.....OO\nOO.....OO\nOO.......\nOO.OOOOOO\nOO.OOOOOO", 19, 7)]),
    ("Achter", [("OOO...\nOOO...\nOOO...\n...OOO\n...OOO\n...OOO", 9, 9), ("OOO...\nOOO...\nOOO...\n...OOO\n...OOO\n...OOO", 33, 9)]),
    ("R-Pentomino", [(".OO\nOO.\n.O.", 22, 10)]),
    ("Eichel", [(".O.....\n...O...\nOO..OOO", 20, 10)]),
    ("Die-hard", [("......O.\nOO......\n.O...OOO", 19, 10)]),
]

def eater():                    # Ausrichtung 1 aus der Suche: gedreht und gespiegelt
    p = ["OO..", "O.O.", "..O.", "..OO"]
    p = [''.join(r) for r in zip(*p[::-1])]
    return '\n'.join(r[::-1] for r in p)

def grid(parts):
    g = [0] * H
    for p, ox, oy in parts:
        for y, row in enumerate((eater() if p == EATER else p).split('\n')):
            for x, c in enumerate(row):
                if c == 'O': g[(y + oy) % H] |= 1 << ((x + ox) % W)
    return g

def encode(g):                  # leere Zeile '.', sonst 12 Buchstaben A..P (je 4 Zellen, hoechste zuerst)
    return ''.join('.' if r == 0 else ''.join(chr(65 + (r >> s & 15)) for s in range(W - 4, -1, -4)) for r in g)

def resolve(o):
    """&marke durch die Befehlsnummer der Marke ersetzen; liefert Code und Befehlszahl."""
    pos, n = {}, 0
    for l in o:
        if l.endswith(':') and not l.startswith('#'): pos[l[:-1]] = n
        elif not l.startswith('#'): n += 1
    return '\n'.join(re.sub(r'&(\w+)$', lambda m: str(pos[m[1]]), l) if l.startswith('set ent') else l for l in o), n

def code():
    o = []; a = o.append
    names = ["Zufall"] + [n for n, _ in PATTERNS]
    pause = len(names) + 1
    a(f"# Conways Game of Life, {W}x{H}, Torus, EIN Hyper-Prozessor (Mindustry v8)")
    for i, n in enumerate(names): a(f"# switch{i+1} = {n}")
    a(f"# switch{pause} = Pause (bleibt an, bis man ihn ausschaltet)")
    a("# TEMPO = Mindestabstand zweier Generationen in Ticks (60 = 1 pro Sekunde)")
    a(f"set TEMPO {TEMPO}")
    a("op sub BASE 2 0.0000000000001")
    a("jump choose always")
    a("# --- Hauptschleife: Schalter, Pause, Tempo, Display-Rueckstau")
    a("main:")
    a("set want -1")
    for i in range(len(names)): a(f"sensor e switch{i+1} @enabled"); a(f"select want notEqual e 0 {i} want")
    a("jump choose greaterThanEq want 0")
    a(f"sensor e switch{pause} @enabled"); a("jump main notEqual e 0")
    a("jump main lessThan @tick next")
    a("sensor e display1 @bufferSize"); a("jump main greaterThan e 300")
    a("# Display neu gebaut oder Spielstand geladen (Zaehler faellt zurueck): Muster neu starten")
    a("sensor e display1 @operations"); a("op lessThan q e ops"); a("set ops e"); a("jump load notEqual q 0")
    a("op add next @tick TEMPO")
    a("# --- Phase A: geaenderte Zeilen uebernehmen, zeichnen, waagerechte Summen bilden")
    a("phaseA:"); a("set CH 0"); a(f"draw col {LIVE} 0 0 0 0 0"); a("set ent &paintL"); a("set cnt 1")
    for y in range(H):
        D, r = f"D{y}", f"r{y}"
        a(f"a{y}:"); a(f"jump a{y}x equal {D} 0")
        a(f"op and w {D} {r}"); a(f"op xor {r} {r} {D}"); a(f"op and v {D} {r}")
        a(f"op or CH CH {1<<y}")
        a(f"op add L {r} {r}"); a(f"op mod L L {M}")
        a(f"op mul R {r} {2**(W-1)}"); a(f"op mod R R {M}")
        a(f"op xor m{y} L R"); a(f"op and n{y} L R"); a(f"op xor s{y} m{y} {r}")
        a(f"op and t m{y} {r}"); a(f"op or c{y} n{y} t")
        a(f"set y {H-1-y}"); a("op add ret @counter 1"); a("jump paint always")
        a(f"a{y}x:")
    a("# ganze Generation auf einmal zeigen")
    a("drawflush display1"); a("jump cleared equal zero 1")
    a("op notEqual e CH 0"); a("op add gen gen e")      # zaehlt nur, wenn sich etwas geaendert hat
    a("print NAME"); a("print gen"); a("printflush message1")
    a("# --- Phase B: naechste Generation, 48 Zellen je Zeile gleichzeitig")
    for y in range(H):
        if y % 2 == 0:
            mask = sum(1 << ((y + d) % H) for d in (-1, 0, 1, 2))
            a(f"op and e CH {mask}"); a(f"jump b{y+2} equal e 0")
        u, d = (y - 1) % H, (y + 1) % H
        for l in (f"xor x s{u} s{d}", f"xor o x m{y}", f"and k s{u} s{d}", f"and x x m{y}", "or k k x",
                  f"or A c{u} c{d}", f"xor p c{u} c{d}", f"or C n{y} k", f"xor q n{y} k", "xor A A C", "or p p q",
                  "and A A p", f"or o o r{y}", "and A A o", f"xor D{y} A r{y}"): a("op " + l)
        if y % 2: a(f"b{y+1}:")
    a("jump main always")
    a("# --- Zeile zeichnen: v = neu lebend, w = gestorben. ent merkt sich die aktuelle Farbe, spart Farbwechsel")
    a("paint:"); a("set @counter ent")
    for me, l1, l2, col, other in (("paintL", "v", "w", DEAD, "paintD"), ("paintD", "w", "v", LIVE, "paintL")):
        a(f"{me}:")
        for k, l in enumerate((l1, l2)):
            if k: a(f"{me}m:"); a(f"jump paintE equal {l} 0"); a(f"draw col {col} 0 0 0 0 0")
            else: a(f"jump {me}m equal {l} 0")
            a(f"{me}{l}:"); a(f"op logn x {l} BASE"); a("op shl b 1 x"); a(f"op sub {l} {l} b")
            a("draw rect x y 1 1 0 0"); a("op add cnt cnt 1"); a(f"jump {me}{l} greaterThan {l} 0")
        a(f"set ent &{other}")
        if me == "paintL": a("jump paintE always")
    a("# Zeichenpuffer fasst 256 Befehle: nur wenn er fast voll ist, vorzeitig abschicken")
    a("paintE:"); a("op add cnt cnt 1"); a("jump paintR lessThan cnt 210")
    a("drawflush display1"); a(f"draw col {LIVE} 0 0 0 0 0"); a("set ent &paintL"); a("set cnt 1"); a("paintR:")
    a("set @counter ret")
    a("# --- Auswahl")
    a("choose:"); a("getlink b want"); a("control enabled b 0 0 0 0"); a("set P 0"); a(f'set NAME "{names[0]}\\nGeneration "')
    for i in range(1, len(names)):
        a(f'select P equal want {i} "{encode(grid(PATTERNS[i-1][1]))}" P'); a(f'select NAME equal want {i} "{names[i]}\\nGeneration " NAME')
    a("# --- Laden: erst alles loeschen (zero=1), dann Muster einlesen")
    a("load:"); a("set zero 1")
    a("load2:"); a("set gen -1"); a("set y 0"); a("read c P 0"); a("set p 1")
    a("row:"); a("set t 0"); a("jump put equal zero 1"); a("jump rnd equal P 0"); a("jump dot equal c 46")
    a("char:"); a("op mul t t 16"); a("op add t t c"); a("read c P p"); a("op add p p 1"); a(f"jump char lessThan t {16**12}")
    a(f"op sub t t {65*(16**12-1)//15}"); a("jump put always")
    a("dot:"); a("read c P p"); a("op add p p 1"); a("jump put always")
    a("rnd:")
    a(f"op rand a {2**W} 0"); a("op or a a u"); a(f"op rand u {2**W} 0"); a("op and t a u")      # rund 3/8 lebend
    a("put:"); a("op mul j y 2"); a("op add y y 1"); a("op add @counter @counter j")
    for y in range(H): a(f"op xor D{y} t r{y}"); a("jump row always" if y < H - 1 else "jump phaseA always")
    a("# --- Bildschirm einrichten: groesste ganze Zellgroesse, zentriert")
    a("cleared:"); a("sensor e display1 @bufferSize"); a("jump cleared greaterThan e 300"); a("set zero 0")
    for l in ("sensor dw display1 @displayWidth", "sensor dh display1 @displayHeight", f"op idiv a dw {W}", f"op idiv b dh {H}",
              "op min s a b", "op idiv a dw 2", "op idiv b dh 2",
              "op add s s 0.01", "draw reset 0 0 0 0 0 0", "draw clear %d %d %d 0 0 0" % FRAME, "draw translate a b 0 0 0 0",
              "draw scale s s 0 0 0 0", f"draw translate {-W//2} {-H//2} 0 0 0 0", f"draw col {DEAD} 0 0 0 0 0", f"draw rect 0 0 {W} {H} 0 0", "jump load2 always"): a(l)
    src, n = resolve(o)
    return src, names, n

# ---------- Schematic ----------
utf = lambda s: struct.pack('>H', len(s.encode())) + s.encode()
def cfg(c):
    if c is None: return b'\0'
    if isinstance(c, bool): return b'\x0a' + bytes([c])
    if isinstance(c, str): return b'\x04\x01' + utf(c)
    if isinstance(c, bytes): return b'\x0e' + struct.pack('>i', len(c)) + c
    if isinstance(c, tuple): return b'\x05' + struct.pack('>bh', *c)
    if isinstance(c, list): return b'\x08' + bytes([len(c)]) + b''.join(struct.pack('>i', (x << 16) | (y & 0xffff)) for x, y in c)
    raise TypeError(c)
def proc(src, links):
    s = src.encode(); b = b'\x01' + struct.pack('>i', len(s)) + s + struct.pack('>i', len(links))
    return zlib.compress(b + b''.join(utf(n) + struct.pack('>hh', x, y) for n, x, y in links), 9)

def schematic(src, names, wall, sandbox, items):
    """Bedienfeld unten (y 0..2), Display darueber, rechts Dome und Prozessor."""
    B = []; dw = 11 if wall else 6; px, py = dw + 1, 7
    links = []
    for i, n in enumerate(names + ["Pause"]):
        x, y = (i % 4) * 3, 2 - i // 4
        B += [("switch", x, y, False), ("message", x + 1, y, n)]
        links.append((f"switch{i+1}", x - px, y - py))
    if wall:
        B += [("tile-logic-display", x, y + 3, None) for x in range(11) for y in range(6)]; disp = (0, 3)
    else:
        B.append(("large-logic-display", 2, 5, None)); disp = (2, 5)
    st = (dw + 3, 3); B.append(("message", *st, ""))
    links += [("display1", disp[0] - px, disp[1] - py), ("message1", st[0] - px, st[1] - py)]
    B += [("overdrive-dome", px, 4, None), ("hyper-processor", px, py, proc(src, links))]
    if sandbox:
        B += [("item-source", dw + 3, 4, (0, items['phase'])), ("item-source", dw + 3, 5, (0, items['silicon'])),
              ("liquid-source", dw + 3, 7, (4, items['cryo'])), ("power-source", dw + 4, 4, [(px - dw - 4, 0)])]
    w, h = max(12, dw + (5 if sandbox else 4)), 9
    kinds = list(dict.fromkeys(b[0] for b in B))
    title = f"Game of Life {W}x{H} " + ("Kachelwand" if wall else "Display") + (" (Sandbox)" if sandbox else "")
    desc = "Ein Hyper-Prozessor, Torus. Schalter anklicken startet das Muster. " + (
        "Mit unendlichen Quellen zum Testen." if sandbox else "Braucht Kryoflüssigkeit am Prozessor; Dome: Strom, Phasengewebe, Silizium.")
    out = struct.pack('>hh', w, h) + b'\x03' + b''.join(utf(k) + utf(v) for k, v in (("name", title), ("description", desc), ("labels", "[]")))
    out += bytes([len(kinds)]) + b''.join(utf(k) for k in kinds) + struct.pack('>i', len(B))
    for k, x, y, c in B: out += bytes([kinds.index(k)]) + struct.pack('>i', (x << 16) | y) + cfg(c) + b'\0'
    return b'msch\x01' + zlib.compress(out, 9)

if __name__ == '__main__':
    src, names, n = code()
    assert n <= 1000, f"zu viele Befehle: {n}"
    os.makedirs('ausgabe', exist_ok=True)
    open('ausgabe/gol_48x24.mlog', 'w', encoding='utf8', newline='\n').write(src)
    ids = dict(phase=11, silicon=9, cryo=3)      # Content-IDs in v8, im Test geprueft
    for f, wall, sb in (("GoL_Display", 0, 0), ("GoL_Kachelwand", 1, 0), ("GoL_Display_Sandbox", 0, 1), ("GoL_Kachelwand_Sandbox", 1, 1)):
        b = schematic(src, names, wall, sb, ids)
        open(f'ausgabe/{f}.msch', 'wb').write(b)
        open(f'ausgabe/{f}.txt', 'w').write(base64.b64encode(b).decode())
    print(n, "Befehle,", len(src.encode()), "Bytes Code")
