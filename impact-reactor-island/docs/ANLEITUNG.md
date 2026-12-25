# Schlagreaktor-Insel

![Bauplan](Bauplan.png)

Drei getrennte Stromnetze, nur durch Dioden verbunden:

| Netz | Inhalt |
|---|---|
| Insel | Reaktor, Kryomischer, Wasserextraktoren, 9 kleine Batterien |
| Reserve | 3 große Batterien für den Notstart, 2 RTG-Generatoren als Notstarter |
| Außennetz | 4 kleine Batterien am rechten Rand, hier schließt du dein Netz an |

## Aufbau

1. `Schlagreaktor-Insel` bauen (13x20). `Schlagreaktor-Insel ohne Wand` nur dort, wo kein fremder Stromknoten in Reichweite ist.
2. Sprengmischung auf die linke Brücke oben, Titan auf die rechte. Immer ein Item je Band, sonst verstopft es, sobald ein Item voll ist. Wasser braucht die Insel nicht, das macht sie selbst.
3. Thorium auf die Brücke unten. Ein volles Lager (300) reicht für etwa 12 Notstarts, du kannst es auch einmal von Hand füllen.
4. Dein Netz mit einem Knoten an eine der vier Batterien rechts anschließen. Beim ersten Mal lädt es die Reserve. Ohne Netz übernimmt das der Notstarter.
5. Der Rest läuft von allein. Der Schalter ist der Hauptschalter und steht nach dem Bau auf Ein.

## Ablauf

| Anzeige | Bedeutung |
|---|---|
| WARTET auf Material oder Reserve | braucht je 20 Sprengmischung und Titan und 40 % Reserve |
| KÜHLUNG FÜLLEN | der Reaktor bleibt aus, bis genug Kryoflüssigkeit da ist |
| FÄHRT HOCH | Strom kommt aus der Reserve |
| LÄDT DIE RESERVE | der Reaktor läuft, gibt aber noch nichts ab |
| STABIL, gibt Strom ab | Reserve voll und 10 Sekunden ruhig gelaufen |
| STÖRUNG, Netz getrennt | die Wärme fällt, die Insel trennt sich vom Netz |
| START ABGEBROCHEN | Material oder Reserve gingen beim Start aus |
| Notstarter lädt die Reserve | die RTG laufen |
| NOTSTARTER OHNE THORIUM | Reserve leer, Außennetz leer und kein Thorium da |
| NETZE VERBUNDEN! | eine fremde Leitung hängt an Insel oder Reserve, bitte trennen |

## Notstarter

Die beiden RTG laufen nur, wenn alles zugleich zutrifft: Der Reaktor steht, die Reserve liegt unter 50 % und das Außennetz kann sie nicht laden. Sonst sind sie abgeschaltet und verbrauchen kein Thorium.

Ganz ohne Strom ist die Reserve nach knapp 2 Minuten bei 40 %, nach gut 3 Minuten gibt der Reaktor wieder Strom ab. Das kostet rund 24 Thorium. Sprengmischung und Titan müssen da sein.

## Gut zu wissen

- Ohne Nachschub hält ein voller Vault rechnerisch rund 26 Minuten. Titan geht zuerst aus, die Sprengmischung würde gut 38 Minuten reichen.
- Wird der Prozessor zerstört, läuft der Reaktor weiter, aber die Reserve leert sich und die RTG verbrauchen Thorium. Nach dem Neubau übernimmt er den laufenden Reaktor.
- Nur die Wand schützt vor automatischen Verbindungen. Baust du einen Knoten ins Innere des Rings, hilft sie nicht.

Geprüft mit den Klassen von Build 28082 in einer simulierten Welt, nicht in einem laufenden Spiel.
