# Game of Life 48x24 – ein Hyper-Prozessor, Torus

## Import
Inhalt einer `.txt`-Datei kopieren, im Spiel **Schematics → Importieren → Aus Zwischenablage**. Oder die `.msch`-Datei importieren.

| Datei | Display | Zelle | Versorgung |
|---|---|---|---|
| `GoL_Display` | großes Logik-Display, 176x176 | 3 px, Balken oben/unten | selbst anschließen |
| `GoL_Kachelwand` | 11x6 Kacheln, 340x180 | 7 px, fast randlos | selbst anschließen |
| `..._Sandbox` | wie oben | wie oben | unendliche Quellen eingebaut |

Selbst anschließen: Kryoflüssigkeit an den Hyper-Prozessor; Strom, Phasengewebe und Silizium an den Overdrive Dome. Ohne Kryoflüssigkeit rechnet der Prozessor nicht, ohne Dome nur mit 40 % Tempo.

## Schalter (von links nach rechts, von oben nach unten)
Zufall · Gleiter · Raumschiffe · Gleiterkanone / Pulsare · Pentadekathlon · Koks Galaxie · Achter / R-Pentomino · Eichel · Die-hard · **Pause**

Neben jedem Schalter steht ein Nachrichtenblock mit dem Namen. Der Block rechts unten neben dem Dome zeigt Muster und Generation.

## Gut zu wissen
- Jede Generation erscheint auf einen Schlag. Ausnahme: Ändern sich sehr viele Zellen gleichzeitig (Anfangsphase der Zufallswelt), ist der Zeichenpuffer mit 256 Befehlen zu klein, und das Bild kommt in zwei oder mehr Teilen. Die Berechnung bleibt trotzdem immer korrekt.
- Der Generationszähler stoppt, sobald sich nichts mehr ändert.
- Anderes Display: im Prozessor als `display1` verbinden. Die Zellgröße passt sich beim nächsten Musterstart an (mindestens 48x24 Pixel).
- Ist das Display nicht im Bild, wartet die Simulation. Nach dem Laden eines Spielstands startet das Muster neu.
- `TEMPO` oben im Code bremst: 6 = höchstens 10 Generationen/s, 60 = eine pro Sekunde.
- Einschränkung: Eine komplett gefüllte Zeile (48 von 48) würde falsch berechnet. Bei den Mustern hier kommt das nicht vor.
- Eigene Muster: in `gol_generator.py` unter `PATTERNS` eintragen und das Skript starten. Der Code nutzt 999 von 1000 Befehlen, also besser ein Muster ersetzen als eines ergänzen.
