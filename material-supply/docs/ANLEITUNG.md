# Material Supply

Flares tragen Items aus dem Kern zu festen Zielen, zum Beispiel Silizium und Phasengewebe zu Overdrive Domes. Es gibt zwei Versionen, beide für bis zu 24 Ziele.

| | Version 1 | Version 2 |
|---|---|---|
| Idee | jeder Flare hat sein festes Ziel | ein Ziel holt sich bei Bedarf einen freien Flare |
| Stark bei | hohem, gleichmäßigem Verbrauch, weil am Ziel immer ein beladener Flare wartet | vielen Zielen mit wenigen Flares, Verlusten und Umbauten |
| Flares für 11 Ziele | 11 | 3 |
| Ohne Ziele | `Delivery` | `Material_Supply_Empty` |
| Beispiel mit 11 Zielen einer bestimmten Karte | `ddelivery` | `Material_Supply` |

## Version 1 einrichten

1. Schematic, Nachrichtenblock und Schalter bauen und beide mit dem Prozessor verbinden. Sie müssen dort `message1` und `switch1` heißen.
2. Im Prozessor `num_dest` auf die Zahl der Ziele setzen und für jedes Ziel `dest1_x`, `dest1_y`, `ore1` und so weiter eintragen. `dest_units` bleibt 1.
3. Pro Ziel einen Flare bauen, dazu etwa zwei als Ersatz für Verluste.

Nach einem Kernausbau den Schalter einmal betätigen, er setzt das Programm zurück. Für hohen Verbrauch einen Logikprozessor nehmen, der Mikroprozessor aus `Delivery` reagiert dann zu langsam.

## Version 2 einrichten

1. Schematic und ein paar Flares bauen. Nachrichtenblock und Schalter sind schon dabei und verbunden.
2. Oben im Prozessor die Ziele eintragen. `ore` 0 heißt: Platz frei.
3. Tragen die Flares noch die Markierung eines anderen Programms, zum Beispiel von Version 1, den Schalter einmal betätigen.

| Zeile | Bedeutung |
|---|---|
| `set UNIT @flare` | welche Einheit fliegt, zum Beispiel auch `@poly` |
| `set KEEP 100` | so viel bleibt von jedem Item im Kern |
| `set FILL 0.6` | geliefert wird, sobald ein Ziel unter 60 % seines Vorrats fällt |

- Ein Flare lädt, was am Ziel fehlt, und 2 Stück mehr für den Verbrauch während des Flugs. Bleibt etwas übrig, nimmt er es zum nächsten Ziel mit, wenn es dort für mindestens die Hälfte reicht. Sonst füllt er erst am Kern auf. Mit weniger als 3 Stück wartet er nicht am Ziel.
- Bei sehr hohem Verbrauch ist der Prozessor der Engpass, nicht der Weg. Dann das Schematic zweimal bauen und die Ziele aufteilen oder einen Hyperprozessor nehmen (braucht Kryoflüssigkeit). Der Mikroprozessor ist für Version 2 zu langsam.
- Ein einzelnes fernes Ziel mit sehr hohem Verbrauch kann auf zwei Plätzen stehen, dann fliegen zwei Flares. Bei allen anderen Zielen schadet das.
- Mehrere dieser Prozessoren können sich dieselben Flares teilen.
- Steht am Ziel kein Gebäude, meldet das der Nachrichtenblock. Alle 20 Sekunden wird erneut nachgesehen.
- Geschütze gehen auch als Ziel. Dort wartet dauerhaft ein beladener Flare, plane dafür je einen zusätzlich ein.

In beiden Versionen bekommt ein Gebäude, das zwei Items braucht, zwei Ziele.

Geprüft mit den Klassen von Build 28082 in einer simulierten Welt, Version 2 noch nicht in einem laufenden Spiel.
