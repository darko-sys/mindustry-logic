#!/usr/bin/env python3
"""Baut Code und Schematics der Schlagreaktor-Insel. Nur Standardbibliothek. Aufruf: python reaktor_generator.py"""
import base64, os, struct, zlib

CODE = """
# Schlagreaktor-Insel by Darko: eigenes Stromnetz, gibt erst Strom ab, wenn der Reaktor stabil laeuft
# battery1 = Insel, battery2 = Reserve (Notstart), battery3 = Aussennetz
# diode1 Reserve > Insel, diode2 Insel > Reserve, diode3 Insel > Aussennetz
# Die vierte Diode (Aussennetz > Reserve) laeuft immer und braucht keinen Prozessor
set START 0.4
set ABBRUCH 0.02
# Bis zu diesem Stand laedt der Notstarter die Reserve, muss ueber START liegen
set NOTSTART 0.5
set phase 1
main:
sensor an switch1 @enabled
sensor warm reactor1 @heat
sensor kryo reactor1 @cryofluid
sensor stab reactor1 @blast-compound
sensor blast vault1 @blast-compound
sensor titan vault1 @titanium
sensor thor container1 @thorium
sensor vorrat generator1 @thorium
sensor inselK battery1 @powerNetCapacity
sensor r battery2 @powerNetStored
sensor resK battery2 @powerNetCapacity
sensor e battery3 @powerNetStored
sensor netzK battery3 @powerNetCapacity
op div r r resK
op div e e netzK
# --- gleiche Kapazitaet heisst: zwei der drei Netze sind verbunden
set fehler 0
jump kurz equal inselK resK
jump kurz equal inselK netzK
jump kurz equal resK netzK
jump getrennt always
kurz:
set fehler 1
getrennt:
jump aus equal an 0
op add @counter @counter phase
jump warten always
jump warten always
jump kuehlen always
jump heizen always
jump laden always
jump stabil always
aus:
set phase 0
set text "[lightgray]AUS (Schalter)"
set reaktor 0
set d1 0
set d3 0
jump stellen always
# --- 1: Material und Reserve muessen fuer einen ganzen Start reichen
warten:
set phase 1
jump uebernehmen greaterThan warm 0.8
set text "[scarlet]WARTET auf Material oder Reserve"
set reaktor 0
set d1 0
set d3 0
jump stellen lessThan blast 20
jump stellen lessThan titan 20
jump stellen lessThan r START
set phase 2
# --- 2: erst Kryofluessigkeit, der Reaktor bleibt so lange aus
kuehlen:
set text "[sky]KUEHLUNG FUELLEN"
set reaktor 0
set d1 1
set d3 0
jump abbruch lessThan titan 1
jump abbruch lessThan r ABBRUCH
jump stellen lessThan kryo 70
jump stellen lessThan stab 2
set phase 3
# --- 3: hochfahren aus der Reserve
heizen:
set text "[orange]FAEHRT HOCH"
set reaktor 1
set d1 1
set d3 0
jump abbruch lessThan stab 1
jump abbruch lessThan kryo 1
jump weiter greaterThan warm 0.6
jump abbruch lessThan r ABBRUCH
weiter:
jump stellen lessThan warm 0.95
# --- auch hier geht es weiter, wenn der Prozessor neu gebaut wurde und der Reaktor noch laeuft
uebernehmen:
set phase 4
set seit @second
# --- 4: Reserve wieder fuellen, dann 10 Sekunden Beobachtung
laden:
set text "[yellow]LAEDT DIE RESERVE"
set reaktor 1
set d1 0
set d3 0
jump stoerung lessThan warm 0.9
jump ruhig greaterThanEq r 0.95
set seit @second
ruhig:
op sub t @second seit
jump stellen lessThan t 10
set phase 5
# --- 5: stabil, Strom geht nach aussen
stabil:
set text "[green]STABIL, gibt Strom ab"
set reaktor 1
set d1 0
set d3 1
jump stellen greaterThanEq warm 0.9
stoerung:
set phase 3
set text "[orange]STOERUNG, Netz getrennt"
set d1 1
set d3 0
jump stellen always
# --- Start abgebrochen: aus, im naechsten Durchlauf wird neu geprueft
abbruch:
set phase 1
set text "[scarlet]START ABGEBROCHEN"
set reaktor 0
set d1 0
set d3 0
stellen:
# --- Notstarter (RTG): nur wenn der Reaktor steht, die Reserve leer ist und das Aussennetz nicht laden kann
set rtg 0
jump ohnertg equal phase 0
jump ohnertg greaterThan phase 3
jump ohnertg greaterThanEq r NOTSTART
op add x r 0.02
jump ohnertg greaterThan e x
set rtg 1
ohnertg:
control enabled generator1 rtg 0 0 0
control enabled generator2 rtg 0 0 0
control enabled diode3 d3 0 0 0
control enabled diode1 d1 0 0 0
control enabled diode2 1 0 0 0
control enabled reactor1 reaktor 0 0 0
# --- Anzeige
print "[red]SCHLAGREAKTOR-INSEL[]\\n"
print text
op mul warm warm 100
op floor warm warm
op mul r r 100
op floor r r
op mul e e 100
op floor e e
print "[]\\nWaerme: "
print warm
print " %\\nReserve: "
print r
print " %\\nAussennetz: "
print e
print " %\\nSprengmischung: "
print blast
print "\\nTitan: "
print titan
print "\\nThorium: "
print thor
jump ohnetext equal rtg 0
set x "\\n[yellow]Notstarter laedt die Reserve[]"
jump mittext greaterThan vorrat 0
set x "\\n[scarlet]NOTSTARTER OHNE THORIUM[]"
mittext:
print x
ohnetext:
jump ende equal fehler 0
print "\\n[scarlet]NETZE VERBUNDEN! Fremde Leitung zur Insel trennen"
ende:
printflush message1
jump main always
"""
UMLAUTE = {"KUEHLUNG FUELLEN": "KÜHLUNG FÜLLEN", "FAEHRT": "FÄHRT", "LAEDT": "LÄDT", "STOERUNG": "STÖRUNG", "Waerme": "Wärme", "Notstarter laedt": "Notstarter lädt", "Aussennetz: ": "Außennetz: "}
def code():
    s = CODE.strip()
    for a, b in UMLAUTE.items(): s = s.replace(a, b)
    return s, sum(not l.startswith('#') and not l.endswith(':') for l in s.split('\n'))

SIZE = {"impact-reactor": 4, "vault": 3, "battery-large": 3, "cryofluid-mixer": 2, "water-extractor": 2, "rtg-generator": 2, "container": 2}
def cells(b):
    n = SIZE.get(b[0], 1); o = (n - 1) // 2
    return [(b[1] - o + i, b[2] - o + j) for i in range(n) for j in range(n)]

CREDITS = "[red]Schlagreaktor-Insel 1.1\n[stat]261225\nby [royal]Darko[]\n[lightgray]© 2026 Darko\nmit Claude Code[]\n\nLinke Brücke: Sprengmischung\nRechte Brücke: Titan\nUntere Brücke: Thorium"
ITEM = {"blast-compound": 14, "titanium": 6, "thorium": 7}
def layout(ring):
    inner = [("impact-reactor", 1, 1, 0, None), ("vault", 2, 6, 0, None),
             ("unloader", 2, 4, 0, (0, ITEM["blast-compound"])), ("unloader", 0, 6, 0, (0, ITEM["titanium"])), ("unloader", 4, 5, 0, (0, ITEM["titanium"])),
             ("cryofluid-mixer", -1, 4, 0, None), ("cryofluid-mixer", 4, 3, 0, None),
             ("water-extractor", -3, 4, 0, None), ("water-extractor", -2, 2, 0, None), ("water-extractor", 6, 3, 0, None),
             ("battery", -3, 3, 0, None), ("battery", 5, 2, 0, None), ("battery", 6, 2, 0, None)]
    inner += [("battery", x, -1, 0, None) for x in range(6)]
    inner += [("battery-large", x, -4, 0, None) for x in (-2, 1, 4)]
    inner += [("diode", 0, -2, 1, None), ("diode", 1, -2, 3, None), ("switch", 2, -2, 0, True), ("message", 4, -2, 0, ""), ("message", 5, -2, 0, CREDITS),
              ("bridge-conveyor", 1, 8, 0, None), ("bridge-conveyor", 3, 8, 0, None)]
    # Notstarter: zwei RTG an der Reserve, Thoriumlager dazwischen
    inner += [("rtg-generator", -2, -7, 0, None), ("unloader", 0, -6, 0, (0, ITEM["thorium"])), ("container", 1, -7, 0, None), ("unloader", 3, -6, 0, (0, ITEM["thorium"])),
              ("rtg-generator", 4, -7, 0, None), ("bridge-conveyor", 3, -7, 0, None)]
    outer = [("diode", 6, -1, 0, None), ("diode", 6, -4, 2, None)] + [("battery", 7, y, 0, None) for y in (-1, -2, -3, -4)]
    outer += [("bridge-conveyor", 1, 10, 0, ("ziel", 0, -2)), ("bridge-conveyor", 3, 10, 0, ("ziel", 0, -2)), ("bridge-conveyor", 3, -9, 0, ("ziel", 0, 2))]
    links = [("reactor1", 1, 1), ("battery1", 2, -1), ("battery2", 1, -4), ("battery3", 7, -2), ("diode1", 0, -2), ("diode2", 1, -2), ("diode3", 6, -1),
             ("switch1", 2, -2), ("message1", 4, -2), ("vault1", 2, 6), ("generator1", -2, -7), ("generator2", 4, -7), ("container1", 1, -7)]
    proc = ("micro-processor", 3, -2, 0, processor(code()[0], [(n, x - 3, y + 2) for n, x, y in links])); inner.append(proc)
    full = {}
    for b in inner + outer:
        for c in cells(b):
            assert c not in full, (b, full[c], c); full[c] = b[0]
    walls = []
    if ring:
        ins = {c for b in inner for c in cells(b)}
        # freie Felder im Inneren gehoeren dazu
        x0, x1, y0, y1 = min(x for x, _ in ins) - 2, max(x for x, _ in ins) + 2, min(y for _, y in ins) - 2, max(y for _, y in ins) + 2
        near = {(x + i, y + j) for x, y in ins for i in (-1, 0, 1) for j in (-1, 0, 1)} - ins
        out, todo = set(), [(x0, y0)]
        while todo:
            c = todo.pop()
            if c in out or c in ins or c in near or not (x0 <= c[0] <= x1 and y0 <= c[1] <= y1): continue
            out.add(c); todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
        edge = {c for c in near if any((c[0] + i, c[1] + j) in out for i in (-1, 0, 1) for j in (-1, 0, 1))}
        walls = [("plastanium-wall", x, y, 0, None) for x, y in sorted(edge) if (x, y) not in full]
        walls += [("plastanium-wall", *c, 0, None) for c in EXTRA if c not in full and c not in edge]
    return walls + inner + outer
EXTRA = []

# ---- Schematic-Format
def utf(s): b = s.encode(); return struct.pack('>H', len(b)) + b
def cfg(c):
    if c is None: return b'\0'
    if isinstance(c, bool): return b'\x0a' + bytes([c])
    if isinstance(c, str): return b'\x04\x01' + utf(c)
    if isinstance(c, tuple) and c[0] == 'ziel': return b'\x07' + struct.pack('>ii', *c[1:])   # Punkt relativ zum Block
    if isinstance(c, tuple) and c[0] == 0 and c[1] >= 0: return b'\x05' + struct.pack('>bh', *c)
    if isinstance(c, tuple): return b'\x07' + struct.pack('>ii', *c)
    return b'\x0e' + struct.pack('>i', len(c)) + c
def processor(src, links):
    b = src.encode()
    return zlib.compress(b'\x01' + struct.pack('>i', len(b)) + b + struct.pack('>i', len(links)) + b''.join(utf(n) + struct.pack('>hh', x, y) for n, x, y in links))
def pack(title, desc, blocks):
    cs = [c for b in blocks for c in cells(b)]; mx, my = min(x for x, _ in cs), min(y for _, y in cs)
    w, h = max(x for x, _ in cs) - mx + 1, max(y for _, y in cs) - my + 1
    kinds = list(dict.fromkeys(b[0] for b in blocks)); tags = (("name", title), ("labels", "[]"), ("description", desc))
    out = struct.pack('>hh', w, h) + bytes([len(tags)]) + b''.join(utf(k) + utf(v) for k, v in tags)
    out += bytes([len(kinds)]) + b''.join(utf(k) for k in kinds) + struct.pack('>i', len(blocks))
    for k, x, y, r, c in blocks: out += bytes([kinds.index(k)]) + struct.pack('>i', ((x - mx) << 16) | (y - my)) + cfg(c) + bytes([r])
    return b'msch\x01' + zlib.compress(out, 9), w, h

if __name__ == '__main__':
    out = 'output'; os.makedirs(out, exist_ok=True); s, n = code(); print(n, "Befehle"); open(f'{out}/Schlagreaktor_Insel.mlog', 'w', encoding='utf8', newline='\n').write(s + '\n')
    for f, title, ring, d in (("Schlagreaktor_Insel", "Schlagreaktor-Insel", 1, "Eigenes Stromnetz mit Notstart-Reserve und Thorium-Notstarter. Gibt erst Strom ab, wenn der Reaktor stabil läuft. Die Plastaniumwände verhindern, dass sich fremde Stromknoten mit der Insel verbinden."),
                              ("Schlagreaktor_Insel_ohne_Wand", "Schlagreaktor-Insel ohne Wand", 0, "Wie die Schlagreaktor-Insel, aber ohne Schutzwand. Nur bauen, wo kein fremder Stromknoten in Reichweite ist.")):
        bl = layout(ring); m, w, h = pack(title, d, bl); open(f'{out}/{f}.msch', 'wb').write(m); open(f'{out}/{f}.txt', 'w').write(base64.b64encode(m).decode())
        print(f, f'{w}x{h}', len(bl), 'Blöcke,', sum(b[0] == 'plastanium-wall' for b in bl), 'Wände')
        if ring:
            g = {c: b[0][0].upper() if b[0] != 'plastanium-wall' else '#' for b in bl for c in cells(b)}; xs = [x for x, _ in g]; ys = [y for _, y in g]
            for y in range(max(ys), min(ys) - 1, -1): print('%4d ' % y + ''.join(g.get((x, y), '.') for x in range(min(xs), max(xs) + 1)))
