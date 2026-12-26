#!/usr/bin/env python3
"""Energieanzeige fuer Mindustry (Build 28082): Speicherstand, Zufluss, Bedarf, Restzeit und Verlauf eines Stromnetzes."""
import base64, os, struct, zlib

CODE = """
# Energieanzeige 1.1 by Darko
# --- Einstellungen: Sekunden je Spalte im Verlauf (42 Spalten), Glaettung in Millisekunden (groesser = ruhiger, aber traeger)
set VERLAUF 6
set GLATT 4000
set GRUEN %4fb35aff
set GELB %e8a33dff
set ROT %d9483bff
set GRAU %5a6070ff
set HELL %e6e9f0ff
set GRUND %16181eff
set MULDE %2a2e38ff
draw clear 22 24 30 0 0 0
main:
# --- Stromblock suchen: der zuletzt verbundene zaehlt
set netz null
set i 0
# (nicht ueber @links: das liefert in Build 28082 nicht die Anzahl)
suche:
getlink b i
jump gefunden strictEqual b null
op add i i 1
jump suche equal b display1
jump suche equal b message1
jump suche equal b cell1
jump suche equal b cell2
set netz b
jump suche always
gefunden:
# --- Messung: ueber jeden Durchlauf werden 8 Messwerte gemittelt, danach wird geglaettet
# Der Zufluss ueber Dioden schwankt im Spiel mit der Bildrate um den wahren Wert, mal doppelt, mal halb.
# Das geometrische Mittel (ueber log) hebt das genau auf, das normale Mittel laege zu hoch.
set neu 0
jump gleichesnetz strictEqual netz altnetz
set altnetz netz
set neu 1
set hsum 0
set hn 0
set mn 0
set mv 0
set mc 0
set me 0
set ma 0
set ml 0
set mneg 0
set mt 0
gleichesnetz:
op add mzur @counter 1
jump messen always
set jetzt @time
jump zeitda lessThanEq mn 0
op div jetzt mt mn
zeitda:
op sub dt jetzt altzeit
op max dt dt 1
set altzeit jetzt
set voll 0
set cap 0
set e1 0
set a1 0
jump ohnewert lessThanEq mn 0
op div voll mv mn
op div cap mc mn
op div e1 me mn
op div a1 ma mn
jump ohnewert equal mneg 1
op div x ml mn
op pow e1 2.718281828459045 x
ohnewert:
set mn 0
set mv 0
set mc 0
set me 0
set ma 0
set ml 0
set mneg 0
set mt 0
# --- gemessene Aenderung des Speichers je Sekunde
op sub d voll alt
op mul d d 1000
op div d d dt
set alt voll
# Solange der Speicher weder voll noch leer ist, gilt genau: Zufluss = Bedarf + Aenderung des Speichers
jump direkt equal neu 1
jump direkt notEqual cap altcap
op mul x cap 0.02
jump direkt lessThanEq voll x
op mul x cap 0.9995
jump direkt greaterThanEq voll x
op add e1 a1 d
direkt:
op add a dt GLATT
op div a dt a
# bleibt ein Wert drei Durchlaeufe lang auf derselben Seite deutlich daneben, ist es eine echte Aenderung: sofort uebernehmen
op sub x e1 gein
op mul y gein 0.3
op abs y y
op add y y 5
op add se se 1
op mul k x sev
set sev x
jump seweg lessThan k 0
op abs x x
jump seok greaterThan x y
seweg:
set se 0
seok:
op sub x a1 gaus
op mul y gaus 0.3
op abs y y
op add y y 5
op add sa sa 1
op mul k x sav
set sav x
jump saweg lessThan k 0
op abs x x
jump saok greaterThan x y
saweg:
set sa 0
saok:
op max x se sa
jump neuwert equal neu 1
jump glatt lessThan x 3
neuwert:
set a 1
set se 0
set sa 0
glatt:
op sub x e1 gein
op mul x x a
op add gein gein x
op sub x a1 gaus
op mul x x a
op add gaus gaus x
set ein gein
set aus gaus
jump neuesnetz notEqual cap altcap
jump neuesnetz equal neu 1
op mul trend trend 0.7
op mul d d 0.3
op add trend trend d
jump messfertig always
neuesnetz:
set altcap cap
set trend 0
messfertig:
set anteil 0
jump keincap lessThanEq cap 0
op div anteil voll cap
keincap:
# Diodenstrom steckt schon in ein; gibt das Netz mehr ab, als es erzeugt, ist ein negativ
op sub bilanz ein aus
op round bilanz bilanz 0
op max zufluss ein 0
op sub aus zufluss bilanz
set deckung 1
jump gedeckt lessThanEq aus 0.01
op div deckung zufluss aus
op min deckung deckung 1
gedeckt:
# --- Zustand bestimmen
set status "STABIL"
set farbe GRUEN
set ton "[green]"
set rest -1
set knapp 0
jump keinnetz strictEqual netz null
op add e cap ein
op add e e aus
jump stromlos lessThanEq e 0
jump ohnespeicher lessThanEq cap 0
op div grenze cap 1000
op sub minus 0 grenze
jump steigt greaterThan trend grenze
jump leer lessThan anteil 0.01
# fast voll und nur leicht schwankend gilt als voll
op mul x minus 5
jump nichtvoll lessThan anteil 0.98
jump nichtvoll lessThan trend x
set status "VOLL"
jump anzeige always
nichtvoll:
jump sinkt lessThan trend minus
jump anzeige always
steigt:
set status "LAEDT"
op sub rest cap voll
op div rest rest trend
jump anzeige lessThan anteil 0.98
set status "VOLL"
set rest -1
jump anzeige always
sinkt:
op div rest voll trend
op abs rest rest
set status "SINKT"
set farbe GELB
set ton "[orange]"
jump anzeige greaterThan rest 60
set status "BALD LEER"
jump rot always
leer:
set status "LEER"
set farbe GELB
set ton "[orange]"
ohnespeicher:
jump anzeige greaterThanEq deckung 0.995
set status "MANGEL"
set knapp 1
jump rot greaterThan deckung 0.1
set status "AUSFALL"
jump rot always
stromlos:
set status "STROMLOS"
set deckung 0
jump rot always
keinnetz:
set status "KEIN NETZ"
set deckung 0
rot:
set farbe ROT
set ton "[scarlet]"
anzeige:
op add mzur @counter 1
jump messen always
# --- Kopfzeile
draw col GRUND 0 0 0 0 0
draw rect 0 62 176 92 0 0
draw col farbe 0 0 0 0 0
draw rect 0 154 176 22 0 0
draw col GRUND 0 0 0 0 0
draw scale 2 2 0 0 0 0
print status
draw print 44 78 @bottom 0 0 0
draw reset 0 0 0 0 0 0
op add mzur @counter 1
jump messen always
# --- Batterie
draw col HELL 0 0 0 0 0
draw rect 8 66 60 78 0 0
draw rect 28 144 20 5 0 0
draw col MULDE 0 0 0 0 0
draw rect 10 68 56 74 0 0
set f GRUEN
jump fuellen greaterThan anteil 0.5
set f GELB
jump fuellen greaterThan anteil 0.2
set f ROT
fuellen:
op add mzur @counter 1
jump messen always
op mul h anteil 74
draw col f 0 0 0 0 0
draw rect 10 68 56 h 0 0
draw col HELL 0 0 0 0 0
draw scale 2 2 0 0 0 0
op mul prozent anteil 100
op round prozent prozent 0
jump mitspeicher greaterThan cap 0
print "--"
jump prozentfertig always
mitspeicher:
print prozent
print "%"
prozentfertig:
draw print 19 49 @bottom 0 0 0
draw reset 0 0 0 0 0 0
op add mzur @counter 1
jump messen always
# --- Balken fuer Zufluss und Bedarf, gemeinsamer Massstab
op max gross zufluss aus
op max gross gross 1
op div gross 94 gross
op mul b1 zufluss gross
op mul b2 aus gross
draw col MULDE 0 0 0 0 0
draw rect 76 128 94 7 0 0
draw rect 76 104 94 7 0 0
draw col GRUEN 0 0 0 0 0
draw rect 76 128 b1 7 0 0
draw col GELB 0 0 0 0 0
draw rect 76 104 b2 7 0 0
draw col HELL 0 0 0 0 0
print "ZUFLUSS"
draw print 76 139 @bottomLeft 0 0 0
print "BEDARF"
draw print 76 115 @bottomLeft 0 0 0
print "BILANZ"
draw print 76 90 @bottomLeft 0 0 0
set v zufluss
op add zur @counter 1
jump zahl always
draw print 170 139 @bottomRight 0 0 0
op add mzur @counter 1
jump messen always
set v aus
op add zur @counter 1
jump zahl always
draw print 170 115 @bottomRight 0 0 0
set vz "+"
set f GRUEN
jump positiv greaterThanEq bilanz 0
set vz "-"
set f ROT
positiv:
draw col f 0 0 0 0 0
print vz
set v bilanz
op add zur @counter 1
jump zahl always
draw print 170 90 @bottomRight 0 0 0
jump verlauf lessThan rest 0
draw col HELL 0 0 0 0 0
set wohin "VOLL IN"
jump ziel greaterThan trend 0
set wohin "LEER IN"
ziel:
print wohin
draw print 76 74 @bottomLeft 0 0 0
set v rest
op add zur @counter 1
jump zeit always
draw print 170 74 @bottomRight 0 0 0
verlauf:
op add mzur @counter 1
jump messen always
# --- Verlauf: eine Spalte alle VERLAUF Sekunden
set h anteil
jump mitcap greaterThan cap 0
set h deckung
mitcap:
op add hsum hsum h
op add hn hn 1
op sub e @second hzeit
jump rahmen lessThan e VERLAUF
set hzeit @second
op div h hsum hn
set hsum 0
set hn 0
op mul h h 52
op max h h 1
# neue Spalte speichern: cell1 = Hoehe, cell2 = Farbe, Platz 63 in cell1 = naechster Platz
read p cell1 63
write h cell1 p
write farbe cell2 p
op add p p 1
op mod p p 42
write p cell1 63
# alles neu zeichnen, links die aelteste und rechts die neueste Spalte
drawflush display1
draw col MULDE 0 0 0 0 0
draw rect 4 4 168 54 0 0
set hx 4
spalte:
read h cell1 p
jump leerspalte lessThanEq h 0
read f cell2 p
draw col f 0 0 0 0 0
draw rect hx 5 4 h 0 0
leerspalte:
op add p p 1
jump weiter lessThan p 42
set p 0
weiter:
op add hx hx 4
jump spalte lessThan hx 172
rahmen:
draw col GRAU 0 0 0 0 0
draw stroke 1 0 0 0 0 0
draw lineRect 3 3 170 56 0 0
drawflush display1
op add mzur @counter 1
jump messen always
# --- Nachrichtenblock (auf Servern ohne Grafik bleibt Displaytext im Puffer, deshalb erst leeren)
printflush null
print "[accent]STROMNETZ: "
print ton
print status
print "[]\\n[lightgray]Speicher:[] "
set v voll
op add zur @counter 1
jump zahl always
print " / "
set v cap
op add zur @counter 1
jump zahl always
print "  ("
print prozent
print " %)\\n[lightgray]Zufluss:[] "
set v zufluss
op add zur @counter 1
jump zahl always
print "/s\\n[lightgray]Bedarf:[] "
set v aus
op add zur @counter 1
jump zahl always
print "/s\\n[lightgray]Bilanz:[] "
print vz
set v bilanz
op add zur @counter 1
jump zahl always
print "/s"
jump textrest lessThan rest 0
print "\\n[lightgray]"
print wohin
print ":[] "
set v rest
op add zur @counter 1
jump zeit always
textrest:
jump textnetz equal knapp 0
op mul e deckung 100
op floor e e 0
print "\\n[scarlet]Nur "
print e
print " % des Bedarfs gedeckt"
textnetz:
jump textende notEqual netz null
print "\\n[scarlet]Stromknoten oder Batterie mit dem Prozessor verbinden"
textende:
printflush message1
jump main always
# --- eine Messung; direkt nach einem Umbau meldet das Netz fuer einen Tick nur Nullen, die zaehlen nicht
messen:
sensor xv netz @powerNetStored
sensor xc netz @powerNetCapacity
sensor xe netz @powerNetIn
sensor xa netz @powerNetOut
op add x xc xe
op add x x xa
jump messende lessThanEq x 0
op add mn mn 1
op add mt mt @time
op add mv mv xv
op add mc mc xc
op add me me xe
op max x xe 0.000001
op log x x 0
op add ml ml x
op add ma ma xa
jump messende greaterThan xe 0
set mneg 1
messende:
set @counter mzur
# --- Zahl v kurz ausgeben: 9999, 54k, 1.2M
zahl:
op abs v v 0
jump tausend greaterThanEq v 10000
op round v v 0
print v
set @counter zur
tausend:
jump million greaterThanEq v 1000000
op idiv v v 1000
print v
print "k"
set @counter zur
million:
op idiv v v 100000
op div v v 10
print v
print "M"
set @counter zur
# --- Zeit v in Sekunden kurz ausgeben
zeit:
set einheit "s"
jump zeitaus lessThan v 120
op div v v 60
set einheit "min"
jump zeitaus lessThan v 120
op div v v 60
set einheit "h"
zeitaus:
op floor v v 0
op min v v 999
print v
print einheit
set @counter zur
"""
def code():
    s = CODE.strip().replace('"LAEDT"', '"LÄDT"')
    return s, sum(not l.startswith('#') and not l.endswith(':') for l in s.split('\n'))
CREDITS = "[red]Energieanzeige 1.1[]\n[stat]261226[]\nby [royal]Darko[]\n[lightgray]© 2026 Darko\nnach einer Idee von GrimReaper\nmit Claude Code[]"
SIZE = {"large-logic-display": 6, "logic-processor": 2}
def cells(b):
    n = SIZE.get(b[0], 1); o = (n - 1) // 2
    return [(b[1] - o + i, b[2] - o + j) for i in range(n) for j in range(n)]
def layout():
    # Display belegt 0..5 / 0..5 (Mitte 2,2), rechts daneben Prozessor, Knoten, Texte
    p = (6, 0); links = [("display1", 2, 2), ("message1", 6, 2), ("node1", 6, 3), ("cell1", 7, 3), ("cell2", 7, 4)]
    return [("large-logic-display", 2, 2, 0, None), ("message", 6, 2, 0, ""), ("message", 7, 2, 0, CREDITS), ("power-node", 6, 3, 0, None), ("memory-cell", 7, 3, 0, None), ("memory-cell", 7, 4, 0, None),
            ("logic-processor", *p, 0, processor(code()[0], [(n, x - p[0], y - p[1]) for n, x, y in links]))]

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
    out = 'output'; os.makedirs(out, exist_ok=True); s, n = code(); open(f'{out}/Energieanzeige.mlog', 'w', encoding='utf8', newline='\n').write(s + '\n')
    m, w, h = pack("Energieanzeige", "Zeigt Speicher, Zufluss, Bedarf, Bilanz, Restzeit und Verlauf eines Stromnetzes. Knoten anschließen oder einen Stromblock direkt mit dem Prozessor verbinden.", layout())
    open(f'{out}/Energieanzeige.msch', 'wb').write(m); open(f'{out}/Energieanzeige.txt', 'w').write(base64.b64encode(m).decode()); print(n, 'Befehle', f'{w}x{h}')
