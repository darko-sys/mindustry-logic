# Game of Life mit Leitprozessor – beliebig viele Rechenprozessoren, Torus

| Schematic | Inhalt |
|---|---|
| `GoLN_Start4` | Leitprozessor + 4 Rechenprozessoren, Wand 14x7, Welt 104x48 |
| `GoLN_Mittel8` | Leitprozessor + 8 Rechenprozessoren, Wand 14x13, Welt 104x96 (bester Kompromiss für alle Muster) |
| `GoLN_Max10` | Leitprozessor + 10 Rechenprozessoren, größtes Display 16x16, Welt 104x120 |
| `GoLN_Rechenprozessor` | ein einzelner Rechenprozessor zum Erweitern |
| `Display_16x16` | nur die größtmögliche Kachelwand (500x500 px) |

`GoLN_Start4`, `GoLN_Mittel8` und `GoLN_Max10` gibt es auch als `_Sandbox` mit eingebauten unendlichen Quellen. Ohne Sandbox: Kryoflüssigkeit oben in die senkrechte Leitung, an den Overdrive Dome Strom, Phasengewebe und Silizium.

## Erweitern
1. `GoLN_Rechenprozessor` hinstellen und mit Kryoflüssigkeit versorgen. Er muss in Reichweite des Leitprozessors stehen (42 Kacheln) und sollte im Bereich des Domes liegen.
2. Leitprozessor anklicken, dann den neuen Prozessor anklicken. Mehr ist nicht zu verbinden.

Der Leitprozessor erkennt ihn, teilt die Welt neu auf und startet das Muster neu. Beim Abreißen genauso. Alle Rechenprozessoren haben denselben Code. Es zählen nur Hyper-Prozessoren.

## Nachrichtenblöcke rechts neben den Schaltern
- oben: Muster und Generation
- unten: Zahl der Rechenprozessoren, Weltgröße, jetziges Display, maximales Display. Außerdem Hinweise, wenn ein Prozessor nicht antwortet, das Display zu klein ist oder ein Muster mehr Prozessoren braucht.

„Maximales Display“ ist die Wand, ab der mehr Kacheln nichts mehr bringen. Das Spiel erlaubt höchstens 16x16 Kacheln.

## Größen
Jeder Rechenprozessor übernimmt 12 Zeilen zu 104 Zellen.

| Rechenprozessoren | Welt | größte Zelle | Kacheln dafür |
|---|---|---|---|
| 1 | 104x12 | 4 px | 14x2 |
| 2 | 104x24 | 4 px | 14x4 |
| 4 | 104x48 | 4 px | 14x7 |
| 8 | 104x96 | 4 px | 14x13 |
| 10 | 104x120 | 4 px | 14x16 |
| 11 | 104x132 | 3 px | 11x13 |
| 14 | 104x168 | 2 px | 7x11 |

Getestet mit 1 bis 16 Rechenprozessoren. Über 41 (500 Zeilen) reicht kein Display mehr.

## Schalter
| Reihe | | | | |
|---|---|---|---|---|
| Welten | Zufall | Kaleidoskop | **Pause** | |
| einzeln und groß | Achter | Pulsar | Koks Galaxie | Pentadekathlon |
| Bewegung | Gleiter | Raumschiffe | Gleiterkanonen | |
| Entwicklung | R-Pentomino | Eichel | Die-hard | |

- Kaleidoskop: Zufallswelt, an beiden Achsen gespiegelt. Sie kann früher zur Ruhe kommen als Zufall.
- Achter, Pulsar, Koks Galaxie, Pentadekathlon: einmal in der Mitte, so groß wie das Display es zulässt.
- Gleiter und Raumschiffe: ein Verband aus drei Stück, etwa doppelt so groß wie in der ganzen Welt.
- Gleiterkanonen: ab 4 Rechenprozessoren vier Kanonen, deren Gleiter sich in der Mitte auslöschen, bei 3 zwei Kanonen, bei 2 eine mit Fresser. Am schönsten mit 6 Rechenprozessoren auf 14x10 Kacheln.
- Pulsar, Koks Galaxie, Raumschiffe und Gleiterkanonen brauchen mindestens 2 Rechenprozessoren.

## Gut zu wissen
- Tempo mit Dome in Generationen/s: Achter und Pentadekathlon etwa 5 bis 6, Pulsar, Galaxie und Gleiter 3,5 bis 4,5, Raumschiffe 2,5 bis 3, Kanonen 2, Zufall und Kaleidoskop 1 bis 1,5. Es hängt kaum von der Prozessorzahl ab.
- Jede Generation erscheint auf einen Schlag. Ausnahme sind Zufall und Kaleidoskop: Ändern sich mehr als rund 200 Zellen je Prozessor, kommt das Bild in mehreren Teilen. Die Berechnung bleibt korrekt.
- `TEMPO` steht oben im Code des Leitprozessors: 6 = höchstens 10 Generationen/s, 60 = eine pro Sekunde.
- Ist das Display nicht im Bild, wartet die Simulation.
- Eigene Muster: `PATTERNS` und `FELD` (Schalterfeld) in `golN_generator.py` (braucht `gol_generator.py` im selben Ordner).
