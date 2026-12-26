# Energieanzeige

![Vorschau](Vorschau.png)

## Aufbau

1. `Energieanzeige` bauen (8x6). Der Prozessor braucht keinen Strom und zeigt deshalb auch einen Totalausfall noch an.
2. Den Stromknoten mit deinem Netz verbinden. Oder den Prozessor direkt mit einer Batterie oder einem Knoten verknüpfen: Das misst, ohne die Netze zu verbinden. Bei mehreren Verknüpfungen zählt die letzte.

**Woran anschließen?** An dein eigentliches Stromnetz, dort zeigt sie, ob Produktion und Verteidigung versorgt sind. Die vier äußeren Batterien der Schlagreaktor-Insel gehören schon zu diesem Netz. Willst du zusätzlich Insel oder Reserve beobachten, baue eine zweite Anzeige ohne Stromknoten und verknüpfe ihren Prozessor direkt mit einer Batterie dort (bis 22 Felder). Niemals den Stromknoten der Anzeige mit Insel oder Reserve verbinden, das würde die Netze zusammenschließen.

Neben der Schlagreaktor-Insel ohne Wand den Stromknoten der Anzeige weglassen, er verbindet sich sonst selbst.

## Anzeige

| Kopfzeile | Bedeutung |
|---|---|
| STABIL, LÄDT, VOLL | alles gut |
| SINKT | der Speicher nimmt ab, darunter steht die Restzeit |
| BALD LEER | weniger als 60 Sekunden bis leer |
| LEER | Speicher leer, der Bedarf ist aber gedeckt |
| MANGEL | Speicher leer, nur ein Teil des Bedarfs ist gedeckt |
| AUSFALL | weniger als 10 % des Bedarfs gedeckt |
| STROMLOS | kein Erzeuger, Verbraucher oder Speicher im Netz |
| KEIN NETZ | kein Stromblock mit dem Prozessor verbunden |

- **Zufluss, Bedarf, Bilanz:** Strom je Sekunde, geglättet. Strom über Dioden ist enthalten. Große Änderungen sind nach etwa 5 Sekunden sichtbar.
- **Verlauf:** Füllstand der letzten gut 4 Minuten, eingefärbt nach Zustand, neueste Werte rechts. Jede Spalte ist der Mittelwert über 6 Sekunden. Ohne Batterien zeigt er den gedeckten Anteil. Die Werte liegen in den beiden Speicherzellen neben dem Prozessor, ohne sie bleibt das Diagramm leer.
- **Einstellen:** Oben im Programm stehen `VERLAUF` (Sekunden je Spalte) und `GLATT` (Glättung in Millisekunden, größer ist ruhiger, aber träger).

## Neu in 1.1

- Zufluss und Bilanz springen nicht mehr. Das Spiel meldet Diodenstrom je nach Bildrate mal viel zu hoch, mal viel zu niedrig. Die Anzeige rechnet ihn jetzt aus Bedarf und Speicheränderung aus.
- Das Diagramm läuft durch, statt im Kreis überschrieben zu werden. Die Lücke vor der neuesten Spalte sah aus wie ein Tiefpunkt.
- Die Kopfzeile wechselt nicht mehr ständig zwischen VOLL und SINKT. Ab 98 % gilt der Speicher als voll, solange er nicht deutlich sinkt.
- Beim Umstieg von 1.0 die ganze Anzeige neu bauen, die Speicherzellen sind neu.

Geprüft mit den Klassen von Build 28082 in einer simulierten Welt, nicht in einem laufenden Spiel.
