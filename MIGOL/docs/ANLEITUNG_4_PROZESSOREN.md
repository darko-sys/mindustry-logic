# Game of Life 96x52 – vier gekoppelte Hyper-Prozessoren, Torus

Import wie bei der kleinen Version: Inhalt der `.txt` in die Zwischenablage kopieren und im Spiel importieren.

- `GoL4_Kachelwand_Sandbox`: unendliche Quellen eingebaut, zum Testen
- `GoL4_Kachelwand`: Kryoflüssigkeit oben in die senkrechte Leitung zwischen den Prozessoren einspeisen; Strom, Phasengewebe und Silizium an den Overdrive Dome

Display: Wand aus 13x7 Kacheln, 4 px je Zelle. Für 5 px je Zelle eine Wand aus 16x9 Kacheln bauen und bei allen vier Prozessoren als `display1` verbinden.

## Schalter (von links nach rechts, von oben nach unten)
Zufall · Gleiter · Raumschiffe · Gleiterkanonen / Pulsare · Pentadekathlon · Koks Galaxie · Achter / R-Pentomino · Eichel · Die-hard · **Pause**

Muster und Generation zeigt der Nachrichtenblock rechts neben dem Schalterfeld.

## Aufbau
| Prozessor | Lage | Spalten | Zusatzaufgabe |
|---|---|---|---|
| 1 | oben links | 0–23 | Takt |
| 2 | oben rechts | 24–47 | Schalter |
| 3 | unten rechts | 48–71 | Name und Generation |
| 4 | unten links | 72–95 | Bildschirm einrichten |

Alle vier warten in jeder Generation aufeinander. Jeder braucht deshalb Kryoflüssigkeit, sonst steht alles still. Nachbarn lesen die Randspalten direkt aus den Variablen des anderen, ohne Speicherblock.

## Gut zu wissen
- Jede Generation erscheint auf einen Schlag. Ausnahme: Ändern sich sehr viele Zellen gleichzeitig (Anfangsphase der Zufallswelt), ist der Zeichenpuffer mit 256 Befehlen zu klein, und das Bild kommt in zwei oder mehr Teilen. Die Berechnung bleibt trotzdem immer korrekt.
- Der Generationszähler stoppt, sobald sich nichts mehr ändert.
- Wurde ein einzelner Prozessor neu gebaut oder bearbeitet, danach ein Muster anklicken. Bis dahin fehlt sein Streifen.
- Ist das Display nicht im Bild, wartet die Simulation. Nach dem Laden eines Spielstands startet das Muster neu.
- `TEMPO` steht oben im Code von Prozessor 1: 6 = höchstens 10 Generationen/s, 60 = eine pro Sekunde.
- Einschränkung: Eine komplett gefüllte Spalte (52 von 52) würde falsch berechnet. Bei den Mustern hier kommt das nicht vor.
- Eigene Muster: `PATTERNS` in `gol4_generator.py` (braucht `gol_generator.py` im selben Ordner).
