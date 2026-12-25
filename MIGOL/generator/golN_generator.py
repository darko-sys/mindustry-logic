#!/usr/bin/env python3
"""Game of Life mit Leitprozessor und beliebig vielen Rechenprozessoren (Torus). Braucht gol_generator.py im selben Ordner.
Jeder Rechenprozessor traegt einen Streifen von 104x12 Zellen bei. Aufruf: python golN_generator.py"""
import base64, os, struct, zlib
from gol_generator import GUN, PULSAR, GLIDER, LWSS, HWSS, eater, cfg, utf, proc, LIVE, DEAD, FRAME, TEMPO, resolve
W, B, R = 104, 52, 12                  # Breite, Bits je Wort, Zeilen je Rechenprozessor
M = 2**B - 1; STEP, SHOW = 0, 1; ALL = 2**(2*R) - 1
MAXCELL, MAXPX, ROOM = 4, 500, 960     # groesste Zelle bei voller Breite, 16 Kacheln, Befehle je Bild
GAL = "OOOOOO.OO\nOOOOOO.OO\n.......OO\nOO.....OO\nOO.....OO\nOO.....OO\nOO.......\nOO.OOOOOO\nOO.OOOOOO"
F8 = "OOO...\nOOO...\nOOO...\n...OOO\n...OOO\n...OOO"
def rows(hp, parts):
    g = [0] * hp
    for p, ox, oy in parts:
        for y, line in enumerate(p.split('\n')):
            for x, ch in enumerate(line):
                if ch == 'O': assert 0 <= y + oy < hp; g[y + oy] |= 1 << ((x + ox) % W)
    return g
def mitte(p):                          # Muster waagerecht in die Weltmitte
    l = p.split('\n'); w = max(map(len, l)); return rows(len(l), [(p, (W - w) // 2, 0)]), w % 2, len(l) % 2
def schritt(g):
    H = len(g); L = [((r << 1) | (r >> W - 1)) & 2**W - 1 for r in g]; Q = [(r >> 1) | ((r & 1) << W - 1) for r in g]; out = []
    for y in range(H):
        u, d = (y - 1) % H, (y + 1) % H; a = b = c = 0      # Zaehler a + 2b + 4c, ab 4 bleibt c stehen
        for v in (L[u], g[u], Q[u], L[y], Q[y], L[d], g[d], Q[d]): k = a & v; a ^= v; k2 = b & k; b ^= k; c |= k2
        out.append(b & ~c & (a | g[y]))
    return out
def kanonen(hp, gap, vor, n):
    """n Kanonen spiegelbildlich, Gleiter loeschen sich in der Mitte aus. vor = Vorlauf des zweiten Teils."""
    x0 = (W - 72 - gap) // 2; teile = [[0] * hp for _ in range(2)]
    for y, line in enumerate(GUN.split('\n')):
        for x, ch in enumerate(line):
            if ch == 'O':
                for unten in range(n // 2):
                    for rechts in (0, 1):
                        teile[unten if n == 4 else rechts][hp - 2 - y if unten else y + 1] |= 1 << (x0 + 71 + gap - x if rechts else x0 + x)
    for _ in range(vor): teile[1] = schritt(teile[1])
    return [a | b for a, b in zip(*teile)]
FLOTTE = [(HWSS, 44, 7), (LWSS, 54, 0), (LWSS, 54, 14)]; KEIL = [(GLIDER, 28, 6), (GLIDER, 22, 6), (GLIDER, 28, 0)]
def doppelt(parts): return parts + [(p, x + 52, y) for p, x, y in parts]
# Kanonen je Welthoehe: (ab Hoehe, Zeilen, Ausschnitt oder None = ganze Welt)
KANONEN = [(24, rows(24, [(GUN, 34, 1), (eater(), 63, 17)]), (40, 24)), (36, kanonen(36, 29, 14, 2), None), (48, kanonen(48, 10, 25, 4), None),
           (60, kanonen(60, 22, 25, 4), None), (72, kanonen(72, 30, 9, 4), None)]
# Name, Art, Zeilen, Mindesthoehe, Ausschnitt (Breite, Hoehe) oder None, halbe Zelle Versatz x/y
def einzeln(name, p, sicht): z, hx, hy = mitte(p); return (name, "ein", z, 12, sicht, hx, hy)
PATTERNS = [
    einzeln("Achter", F8, (16, 16)), einzeln("Pulsar", PULSAR, (21, 21)), einzeln("Koks Galaxie", GAL, (19, 19)), einzeln("Pentadekathlon", "O" * 10, (22, 15)),
    ("Gleiter", "verband", rows(9, doppelt(KEIL)), 12, None, 0, 0), ("Raumschiffe", "ein", rows(18, doppelt(FLOTTE)), 24, (B, 24), 0, 0),
    ("Gleiterkanonen", "kanonen", None, 24, None, 0, 0),
    einzeln("R-Pentomino", ".OO\nOO.\n.O.", None), einzeln("Eichel", ".O.....\n...O...\nOO..OOO", None), einzeln("Die-hard", "......O.\nOO......\n.O...OOO", None)]
PATTERNS = [p if p[0] != "Pulsar" else p[:3] + (24,) + p[4:] for p in PATTERNS]; PATTERNS = [p if p[0] != "Koks Galaxie" else p[:3] + (24,) + p[4:] for p in PATTERNS]
NAMES = ["Zufall", "Kaleidoskop"] + [p[0] for p in PATTERNS]; K = len(NAMES)
FELD = [["Zufall", "Kaleidoskop", "Pause"], ["Achter", "Pulsar", "Koks Galaxie", "Pentadekathlon"], ["Gleiter", "Raumschiffe", "Gleiterkanonen"], ["R-Pentomino", "Eichel", "Die-hard"]]

def welt(H, i):                        # Startbild von Muster i (ab 2) wie im Spiel, None = zu wenig Zeilen
    name, art, z, mn, *_ = PATTERNS[i - 2]
    if H < mn: return None
    if art == "kanonen": z = [k for k in KANONEN if k[0] <= H][-1][1]
    hh = H // 2 if art == "verband" and H >= 48 else H; top = (hh - len(z)) // 2; g = [0] * H
    for y in range(H):
        if 0 <= y % hh - top < len(z): g[y] = z[y % hh - top]
    return g
def encode(g):                          # Zeile: '.' leer | 13 Buchstaben links + ('=' gleich | '.' leer | 13 Buchstaben) rechts
    w = lambda v: ''.join(chr(65 + (v >> s & 15)) for s in range(B - 4, -1, -4))
    return ''.join('.' if r == 0 else w(r & M) + ('=' if r >> B == r & M else '.' if r >> B == 0 else w(r >> B)) for r in g)

class Code(list):
    def __call__(s, t):
        for l in t.strip().split('\n'): s.append(l.strip())

def worker():
    a = Code()
    a("""# Game of Life: RECHENPROZESSOR (alle gleich). Nur kuehlen und vom Leitprozessor aus verbinden.
    # up, dn, boss, disp, Y0, f und req schreibt der Leitprozessor hinein.
    op sub BASE 2 0.0000000000001
    main:
    jump fire notEqual f 0
    read g boss "go"
    jump main lessThanEq g done
    read cmd boss "cmd"
    read due boss "due"
    read CH boss "ch0"
    # --- fertige Generation im verabredeten Tick zeigen
    show:
    jump show lessThan @tick due
    drawflush disp""")
    a(f"draw col {LIVE} 0 0 0 0 0"); a("set ent &paintL\nset cnt 1"); a(f"jump finish equal cmd {SHOW}")
    a("# --- Aenderungen uebernehmen und zeichnen, erst linke, dann rechte Haelfte\nset off 0")
    for w in (0, 1):
        if w: a(f"draw translate {B} 0 0 0 0 0\nset off {B}")
        for j in range(R):
            i = 2 * j + w
            a(f"""jump a{i} equal D{i} 0
            op and w D{i} r{i}
            op xor r{i} r{i} D{i}
            op and v D{i} r{i}
            op or CH CH {1 << i}
            op sub y Y0 {j}
            op add ret @counter 1
            jump paint always
            a{i}:""")
    a(f"draw translate -{B} 0 0 0 0 0")
    a("# --- waagerechte Teilsummen; Uebertrag zwischen linker und rechter Haelfte")
    for j in range(R):
        p, q = 2 * j, 2 * j + 1
        a(f"op and t CH {3 << p}\njump s{j}x equal t 0")
        for i, o in ((p, q), (q, p)):
            a(f"""op shr t r{o} {B-1}
            op add L r{i} r{i}
            op or L L t
            op and L L {M}
            op and t r{o} 1
            op mul t t {2**(B-1)}
            op shr Q r{i} 1
            op or Q Q t
            op xor m{i} L Q
            op and n{i} L Q
            op xor s{i} m{i} r{i}
            op and t m{i} r{i}
            op or c{i} n{i} t""")
        a(f"s{j}x:")
    a("""# --- Rand mit den Nachbarn austauschen
    set ready g
    w1:
    read q up "ready"
    jump w1 lessThan q g
    w2:
    read q dn "ready"
    jump w2 lessThan q g""")
    for v, who, src in (("su0", "up", f"s{2*R-2}"), ("su1", "up", f"s{2*R-1}"), ("cu0", "up", f"c{2*R-2}"), ("cu1", "up", f"c{2*R-1}"), ("hu", "up", "CH"),
                        ("sd0", "dn", "s0"), ("sd1", "dn", "s1"), ("cd0", "dn", "c0"), ("cd1", "dn", "c1"), ("hd", "dn", "CH")): a(f'read {v} {who} "{src}"')
    a("# --- naechste Generation, 52 Zellen gleichzeitig")
    for j in range(R):
        if j % 2 == 0:
            a(f"op and e CH {sum(3 << 2*k for k in range(j-1, j+3) if 0 <= k < R)}")
            if j == 0: a(f"op and q hu {3 << 2*R-2}\nop or e e q")
            if j == R - 2: a("op and q hd 3\nop or e e q")
            a(f"jump b{j+2} equal e 0")
        for w in (0, 1):
            i = 2 * j + w; u = f"u{w}" if j == 0 else i - 2; d = f"d{w}" if j == R - 1 else i + 2
            for l in (f"xor x s{u} s{d}", f"xor o x m{i}", f"and k s{u} s{d}", f"and x x m{i}", "or k k x", f"or A c{u} c{d}", f"xor p c{u} c{d}",
                      f"or C n{i} k", f"xor q n{i} k", "xor A A C", "or p p q", "and A A p", f"or o o r{i}", "and A A o", f"xor D{i} A r{i}"): a("op " + l)
        if j % 2: a(f"b{j+1}:")
    a("""finish:
    set done g
    jump main always
    # --- Leitprozessor bittet einzeln ums Zeigen (zu viel fuer ein Bild)
    fire:
    set f 0""")
    a(f"set cmd {SHOW}\njump show always")
    a("# --- Wort zeichnen: v = neu lebend, w = gestorben. ent merkt sich die aktuelle Farbe\npaint:\nset @counter ent")
    for me, l1, l2, col, other in (("paintL", "v", "w", DEAD, "paintD"), ("paintD", "w", "v", LIVE, "paintL")):
        a(f"{me}:")
        for k, l in enumerate((l1, l2)):
            a(f"{me}m:\njump paintE equal {l} 0\ndraw col {col} 0 0 0 0 0" if k else f"jump {me}m equal {l} 0")
            a(f"""{me}{l}:
            op logn x {l} BASE
            op shl b 1 x
            op sub {l} {l} b
            draw rect x y 1 1 0 0
            op add cnt cnt 1
            jump {me}{l} greaterThan {l} 0""")
        a(f"set ent &{other}")
        if me == "paintL": a("jump paintE always")
    a(f"""# Zeichenpuffer fast voll: beim Leitprozessor um einen Platz im Bild bitten
    paintE:
    op add cnt cnt 1
    jump paintR lessThan cnt 205
    op sub t 0 off
    draw translate t 0 0 0 0 0
    set req 1
    full:
    jump full notEqual req 0
    drawflush disp
    draw col {LIVE} 0 0 0 0 0
    set ent &paintL
    draw translate off 0 0 0 0 0
    set cnt 2
    paintR:
    set @counter ret""")
    return resolve(a)

NIB = ''.join(chr(65 + v) * {0: 10, 1: 6, 2: 0, 3: 2, 4: 1}[bin(v).count('1')] if bin(v).count('1') != 2 else chr(65 + v) * (4 if v in (5, 6, 10) else 3) for v in range(16))
REV = ''.join(chr(65 + int(f"{v:04b}"[::-1], 2)) for v in range(16)); assert len(NIB) == 64     # 3 von 8 Zellen leben
def leader():
    a = Code()
    a("# Game of Life: LEITPROZESSOR. Mit jedem Rechenprozessor verbinden, er teilt die Welt selbst auf.")
    for i, n in enumerate(NAMES): a(f"# switch{i+1} = {n}")
    a(f"""# switch{K+1} = Pause; message1 = Muster und Generation; message2 = Prozessoren und Displaygroesse
    # TEMPO = Mindestabstand zweier Generationen in Ticks (60 = 1 pro Sekunde)
    set TEMPO {TEMPO}
    op floor go @tick 0
    set cg go
    set cmd {SHOW}
    set want 0
    set links -1
    # --- warten, bis alle fertig sind; dabei Platz im Bild vergeben
    main:
    # (nicht @links: in Build 28082 liefert das die Sensor-Eigenschaft statt der Anzahl)
    getlink q links
    jump scan notEqual q null
    op sub q links 1
    getlink q q
    jump scan equal q null
    jump main equal n 0
    jump same equal @tick lt
    set lt @tick
    op add upd upd 1
    same:
    set left 0
    op sub e upd gu
    jump closed lessThan e 2
    sensor q display1 @bufferSize
    jump closed notEqual q 0
    set left 3
    closed:
    set late 0
    set b first
    set k 0
    lp:
    read q b "req"
    jump nogrant equal q 0
    jump nogrant lessThan left 1
    write 0 b "req"
    op sub left left 1
    set gu upd
    nogrant:
    read q b "done"
    select late notEqual q go 1 late
    read b b "dn"
    op add k k 1
    jump lp lessThan k n
    jump idle equal late 0
    jump main lessThan @tick limit
    # --- jemand haengt: Display ausser Sicht, ohne Kuehlung oder neu geladen
    sensor q display1 @bufferSize
    jump again notEqual q 0
    # wer schon vor dem Randaustausch haengt, ist der Schuldige; seine Nachbarn warten nur auf ihn
    set nm "ready"
    jump seek equal cmd 0
    seekd:
    set nm "done"
    seek:
    set b first
    set k 1
    find:
    read q b nm
    jump found notEqual q go
    read b b "dn"
    op add k k 1
    jump find lessThanEq k n
    jump seekd equal nm "ready"
    jump main always
    found:
    read q b "boss"
    jump scan equal q null
    set HINT "\\n[scarlet]Rechenprozessor "
    set HINT2 k
    set HINT3 " antwortet nicht: Kühlung prüfen"
    op add ret @counter 1
    jump info always
    again:
    op add limit @tick 300
    jump main always
    # --- alle fertig: einmal pro Schritt auswerten
    idle:
    jump counted equal cg go
    set cg go
    set sum 0
    set ch 0
    set b first
    set k 0
    l2:
    read q b "cnt"
    op add sum sum q
    read q b "CH"
    op or ch ch q
    read b b "dn"
    op add k k 1
    jump l2 lessThan k n
    jump counted equal cmd {SHOW}
    op notEqual e ch 0
    op add gen gen e
    print NAME
    print gen
    printflush message1
    counted:""")
    for i in range(K): a(f"sensor e switch{i+1} @enabled\nselect want notEqual e 0 {i} want")
    a(f"""sensor pause switch{K+1} @enabled
    jump fits lessThan sum {ROOM}
    # --- mehr Zeichenbefehle, als ein Bild fasst: gruppenweise zeigen
    set b first
    set k 0
    set acc 0
    fl:
    read c b "cnt"
    op add acc acc c
    jump fnow lessThan acc {ROOM}
    op add ret @counter 1
    jump drain always
    set acc c
    fnow:
    write 1 b "f"
    read b b "dn"
    op add k k 1
    jump fl lessThan k n
    op add ret @counter 1
    jump drain always
    set sum 0
    fits:
    sensor q display1 @bufferSize
    jump main notEqual q 0
    jump load greaterThanEq want 0
    jump run equal pause 0
    jump main equal cmd {SHOW}
    set cmd {SHOW}
    jump adv always
    run:
    jump main lessThan @tick next
    # Display neu gebaut oder Spielstand geladen: Muster neu starten
    sensor e display1 @operations
    op lessThan q e ops
    set ops e
    jump step equal q 0
    set want last
    jump main always
    step:
    op add next @tick TEMPO
    set ch0 0
    set cmd {STEP}
    adv:
    op add due @tick 1
    op add limit @tick 600
    set gu upd
    op add go go 1
    jump main always
    drain:
    set lt @tick
    d1:
    jump d1 equal @tick lt
    set lt @tick
    d2:
    jump d2 equal @tick lt
    d3:
    sensor e display1 @bufferSize
    jump d3 notEqual e 0
    set @counter ret
    # --- Rechenprozessoren suchen und zum Ring verketten
    scan:
    set must 1
    set n 0
    set i 0
    s:
    getlink b i
    jump sd equal b null
    op add i i 1
    sensor t b @type
    jump s notEqual t @hyper-processor
    write display1 b "disp"
    jump sf equal n 0
    write prev b "up"
    write b prev "dn"
    jump sc always
    sf:
    set first b
    sc:
    set prev b
    op add n n 1
    jump s always
    sd:
    set links i
    op mul H n {R}
    set HINT ""
    set HINT2 ""
    set HINT3 ""
    op add ret @counter 1
    jump info always
    jump main equal n 0
    write prev first "up"
    write first prev "dn"
    set b first
    op sub y H 1
    set k 0
    s2:
    write y b "Y0"
    op sub y y {R}
    write go b "ready"
    write @this b "boss"
    read b b "dn"
    op add k k 1
    jump s2 lessThan k n
    op add limit @tick 600
    select want lessThan want 0 last want
    jump main always
    # --- Nachricht: Prozessoren, Welt, Display
    info:
    sensor dw display1 @displayWidth
    sensor dh display1 @displayHeight
    op idiv s dw {W}
    op idiv e dh H
    op min s s e
    op idiv e {MAXPX} H
    op min e e {MAXCELL}
    op mul tw e {W}
    op add tw tw {12+31}
    op idiv tw tw 32
    op mul th e H
    op add th th {12+31}
    op idiv th th 32
    print "Rechenprozessoren: "
    print n
    jump some greaterThan n 0
    print "\\nLeitprozessor mit mindestens einem verbinden"
    jump flush always
    some:
    print "\\nWelt: {W} x "
    print H
    print " Zellen\\nDisplay jetzt: "
    print dw
    print " x "
    print dh
    print " px, "
    print s
    print " px je Zelle\\nMaximales Display: "
    print tw
    print " x "
    print th
    print " Kacheln, "
    print e
    print " px je Zelle"
    print HINT
    print HINT2
    print HINT3
    jump flush greaterThan s 0
    print "\\n[scarlet]Display zu klein für diese Welt"
    flush:
    printflush message2
    set @counter ret
    # --- Muster laden: erst das letzte Bild fertig zeigen
    load:
    jump ready equal cmd {SHOW}
    set cmd {SHOW}
    jump adv always
    ready:
    getlink b want
    control enabled b 0 0 0 0
    set HP 0
    set MIN 0
    set vw {W}
    set vh H
    set hx 0
    set hy 0
    set zwei 0
    set NM "{NAMES[0]}\\nGeneration "
    jump chosen equal want 0
    set NM "{NAMES[1]}\\nGeneration "
    jump chosen equal want 1""")
    for i, (n, art, z, mn, sicht, hx, hy) in enumerate(PATTERNS, 2):
        if i < K - 1: a(f"jump n{i} notEqual want {i}")
        a(f'set NM "{n}\\nGeneration "\nset MIN {mn}')
        if art == "kanonen":
            for k, (h, z, sicht) in enumerate(KANONEN):
                if k: a(f"jump chosen lessThan H {h}")
                a(f'set P "{encode(z)}"\nset HP {len(z)}\nset vw {sicht[0] if sicht else W}\nset vh {sicht[1] if sicht else "H"}')
        else:
            a(f'set P "{encode(z)}"\nset HP {len(z)}')
            if sicht: a(f"set vw {sicht[0]}\nset vh {sicht[1]}")
            if hx: a("set hx 1")
            if hy: a("set hy 1")
            if art == "verband": a("set zwei 1")
        if i < K - 1: a(f"jump chosen always\nn{i}:")
    a(f"""chosen:
    set HINT ""
    set HINT2 ""
    set HINT3 ""
    jump enough greaterThanEq H MIN
    set HINT "\\n[scarlet]Dieses Muster braucht mindestens "
    op idiv HINT2 MIN {R}
    set HINT3 " Rechenprozessoren"
    op add ret @counter 1
    jump info always
    op sub want must 1
    jump main always
    enough:
    set must 0
    set last want
    set NAME NM
    # Verbaende stehen in jedem Weltviertel gleich: ein Viertel fuellt das Display nahtlos
    set hh H
    jump one equal zwei 0
    set vw {B}
    jump one lessThan H 48
    op idiv hh H 2
    set vh hh
    one:
    op min vh vh H
    op sub top hh HP
    op idiv top top 2
    set want -1
    print "Muster wird geladen ..."
    printflush message1
    op add ret @counter 1
    jump info always
    # --- Bildschirm einrichten: groesste ganze Zellgroesse fuer den Ausschnitt, zentriert
    op idiv vs dw vw
    op idiv e dh vh
    op min vs vs e
    op mul e hx vs
    op add e e dw
    op idiv ax e 2
    op mul e hy vs
    op sub e dh e
    op idiv ay e 2
    # in zwei Stufen, ein einzelner Schritt geht nur bis 25
    op div e vs 2
    op add e e 0.01
    draw reset 0 0 0 0 0 0
    draw clear {FRAME[0]} {FRAME[1]} {FRAME[2]} 0 0 0
    draw translate ax ay 0 0 0 0
    draw scale e e 0 0 0 0
    draw scale 2.01 2.01 0 0 0 0
    op idiv b H -2
    draw translate {-W//2} b 0 0 0 0
    draw col {DEAD} 0 0 0 0 0
    draw rect 0 0 {W} H 0 0
    drawflush display1
    # --- Zeilen entschluesseln und auf die Prozessoren verteilen
    set YE H
    set kal 0
    jump rows notEqual last 1
    set kal 1
    op idiv YE H 2
    read mb first "up"
    rows:
    set Y 0
    set j 0
    set b first
    row:
    set t0 0
    set t1 0
    jump rnd equal HP 0
    op mod e Y hh
    op sub e e top
    jump put lessThan e 0
    jump put greaterThanEq e HP
    jump cont notEqual e 0
    read c P 0
    set p 1
    cont:
    jump skip equal c 46
    op add ret @counter 1
    jump word always
    set t0 t
    jump skip equal c 46
    jump differ notEqual c 61
    set t1 t0
    skip:
    read c P p
    op add p p 1
    jump put always
    differ:
    op add ret @counter 1
    jump word always
    set t1 t
    jump put always
    word:
    set t 1
    char:
    op mul t t 16
    op add t t c
    op sub t t 65
    read c P p
    op add p p 1
    jump char lessThan t {2**B}
    op sub t t {2**B}
    set @counter ret
    # Kaleidoskop: 13 mal 4 Zellen wuerfeln, rechts gespiegelt
    kalr:
    set u 13
    set v 1
    kl:
    op rand e 64 0
    read c "{NIB}" e
    op sub c c 65
    op mul t0 t0 16
    op add t0 t0 c
    read c "{REV}" c
    op sub c c 65
    op mul c c v
    op add t1 t1 c
    op mul v v 16
    op sub u u 1
    jump kl greaterThan u 0
    jump put always
    rnd:
    jump kalr equal kal 1""")
    for v in ("t0", "t1"): a(f"op rand a {2**B} 0\nop or a a u\nop rand u {2**B} 0\nop and {v} a u")
    a(f"""put:
    op mul q j 6
    set t t0
    op add ret @counter 1
    jump store always
    op add q q 3
    set t t1
    op add ret @counter 1
    jump store always
    jump nomir equal kal 0
    set sb b
    set b mb
    op sub q 69 q
    set t t0
    op add ret @counter 1
    jump store always
    op add q q 3
    set t t1
    op add ret @counter 1
    jump store always
    set b sb
    jump nomir lessThan j {R-1}
    read mb mb "up"
    nomir:
    op add Y Y 1
    op add j j 1
    jump more lessThan j {R}
    set j 0
    read b b "dn"
    more:
    jump row lessThan Y YE
    set gen -1
    set ch0 {ALL}
    set cmd {STEP}
    op add next @tick TEMPO
    set ops 0
    jump adv always
    store:
    op add @counter @counter q""")
    for i in range(2 * R): a(f'write t b "D{i}"\nwrite 0 b "r{i}"\njump stored always')
    a("stored:\nset @counter ret")
    return resolve(a)

def schematic(n, sandbox, wand, items, title):
    lead, _ = leader(); work, _ = worker(); BL = []; sw = {}
    for r, reihe in enumerate(FELD):
        for k, nm in enumerate(reihe): x, y = k * 3, 2 - r; BL += [("switch", x, y, False), ("message", x + 1, y, nm)]; sw[nm] = (x, y)
    sw = [sw[nm] for nm in NAMES + ["Pause"]]; tw, th = wand; big = th > 7
    BL += [("tile-logic-display", x, y + 3, None) for x in range(tw) for y in range(th)]
    m1, m2 = (12, 2), (12, 1); BL += [("message", *m1, ""), ("message", *m2, "")]
    x0 = tw + 1; lvl = (th - 1) // 3                # Prozessoren links und rechts der Kuehlleitung
    pos = [(x, 4 + 3 * r) for r in range(lvl) for x in (x0, x0 + 4)]
    if big: pos = pos[::-1]; dome, boss, y0, y1 = (x0, 1), (x0 + 4, 1), 0, 2 + 3 * lvl
    else: pos = [(x0, 8), (x0 + 4, 8), (x0, 5), (x0 + 4, 5)]; dome, boss, y0, y1 = (x0, 2), (x0 + 4, 2), 1, 9
    px = x0 + 2; pos = pos[:n]
    BL += [("overdrive-dome", *dome, None)] + [("liquid-router", px, y, None) for y in range(y0, y1 + 1)]
    L = [(f"switch{k+1}", *p) for k, p in enumerate(sw)] + [("display1", 0, 3), ("message1", *m1), ("message2", *m2)] + [(f"processor{k+1}", *p) for k, p in enumerate(pos)]
    BL.append(("hyper-processor", *boss, proc(lead, [(nm, x - boss[0], y - boss[1]) for nm, x, y in L])))
    BL += [("hyper-processor", *p, proc(work, [])) for p in pos]
    if sandbox:
        dx, dy = dome
        s = [(dx - 2, dy - 1), (dx - 2, dy), (dx - 2, dy + 1)] if big else [(dx - 1, dy - 2), (dx, dy - 2), (dx + 1, dy - 2)]
        BL += [("item-source", *s[0], (0, items['phase'])), ("item-source", *s[1], (0, items['silicon'])),
               ("power-source", *s[2], [(dx - s[2][0], dy - s[2][1])]), ("liquid-source", px, y1 + 1, (4, items['cryo']))]
    desc = "Leitprozessor plus beliebig viele Rechenprozessoren. Schalter anklicken startet das Muster. " + (
        "Mit unendlichen Quellen zum Testen." if sandbox else "Kryoflüssigkeit oben in die Leitung; Dome: Strom, Phasengewebe, Silizium.")
    return pack(title + (" (Sandbox)" if sandbox else ""), desc, BL)

def pack(title, desc, BL):
    lo = min(b[2] for b in BL); BL = [(k, x, y - min(lo, 0), c) for k, x, y, c in BL]
    kinds = list(dict.fromkeys(b[0] for b in BL)); big = {"hyper-processor": 1, "overdrive-dome": 1}
    w = max(b[1] + big.get(b[0], 0) for b in BL) + 1; h = max(b[2] + big.get(b[0], 0) for b in BL) + 1
    tags = (("name", title), ("labels", "[]"), ("description", desc))
    out = struct.pack('>hh', w, h) + bytes([len(tags)]) + b''.join(utf(k) + utf(v) for k, v in tags)
    out += bytes([len(kinds)]) + b''.join(utf(k) for k in kinds) + struct.pack('>i', len(BL))
    for k, x, y, c in BL: out += bytes([kinds.index(k)]) + struct.pack('>i', (x << 16) | y) + cfg(c) + b'\0'
    return b'msch\x01' + zlib.compress(out, 9)

if __name__ == '__main__':
    os.makedirs('ausgabe', exist_ok=True)
    for f, (s, n) in (("golN_leitprozessor", leader()), ("golN_rechenprozessor", worker())):
        print(f, n, "Befehle,", len(s.encode()), "Bytes"); assert n <= 1000
        open(f'ausgabe/{f}.mlog', 'w', encoding='utf8', newline='\n').write(s)
    ids = dict(phase=11, silicon=9, cryo=3)
    out = {"GoLN_Start4": schematic(4, 0, (14, 7), ids, "Game of Life N, Start mit 4"), "GoLN_Start4_Sandbox": schematic(4, 1, (14, 7), ids, "Game of Life N, Start mit 4"),
           "GoLN_Mittel8": schematic(8, 0, (14, 13), ids, "Game of Life N, Mittel mit 8"), "GoLN_Mittel8_Sandbox": schematic(8, 1, (14, 13), ids, "Game of Life N, Mittel mit 8"),
           "GoLN_Max10": schematic(10, 0, (16, 16), ids, "Game of Life N, Maximum mit 10"), "GoLN_Max10_Sandbox": schematic(10, 1, (16, 16), ids, "Game of Life N, Maximum mit 10"),
           "GoLN_Rechenprozessor": pack("Game of Life N, Rechenprozessor", "Zum Erweitern: hinstellen, kühlen, dann den Leitprozessor anklicken und mit diesem verbinden.", [("hyper-processor", 1, 1, proc(worker()[0], []))]),
           "Display_16x16": pack("Display 16x16 (Maximum)", "Größtmögliche Kachelwand, 500 x 500 Pixel.", [("tile-logic-display", x, y, None) for x in range(16) for y in range(16)])}
    for f, b in out.items():
        open(f'ausgabe/{f}.msch', 'wb').write(b); open(f'ausgabe/{f}.txt', 'w').write(base64.b64encode(b).decode())
