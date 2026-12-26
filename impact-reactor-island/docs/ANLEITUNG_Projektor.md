# Schlagreaktor-Insel mit Projektor

Wie die Schlagreaktor-Insel, dazu ein Beschleunigungs-Projektor im Mauerring. Grundfläche unverändert 13x20.

| Unter Volllast | Abgabe ans Netz | Sprengmischung | Titan | Voller Vault reicht |
|---|---|---|---|---|
| Insel ohne Projektor | 5.900/s | 0,43/s | 0,63/s | 27 min |
| Projektor ohne Phasengewebe | 8.650/s | 0,64/s | 0,93/s | 18 min |
| **Projektor mit Phasengewebe** | **13.090/s** | 0,96/s | 1,39/s | 12 min |

![Bauplan](Bauplan_Projektor.png)

Drei getrennte Stromnetze, nur durch Dioden verbunden:

| Netz | Inhalt |
|---|---|
| Insel | Reaktor, Kryomischer, Wasserextraktoren, 9 kleine Batterien, Projektor |
| Reserve | 3 große Batterien für den Notstart, 2 RTG-Generatoren als Notstarter |
| Außennetz | 4 kleine Batterien am rechten Rand, hier schließt du dein Netz an |

## Aufbau

1. `Schlagreaktor-Insel mit Projektor` bauen (13x20). `Schlagreaktor-Insel mit Projektor, ohne Wand` nur dort, wo kein fremder Stromknoten in Reichweite ist.
2. Sprengmischung auf die linke Brücke oben, Titan auf die rechte. Immer ein Item je Band, sonst verstopft es, sobald ein Item voll ist. Wasser braucht die Insel nicht, das macht sie selbst.
3. Thorium auf die Brücke unten. Ein volles Lager (300) reicht für etwa 12 Notstarts, du kannst es auch einmal von Hand füllen.
4. Dein Netz mit einem Knoten an eine der vier Batterien rechts anschließen. Beim ersten Mal lädt es die Reserve. Ohne Netz übernimmt das der Notstarter.
5. Phasengewebe auf die Brücke am rechten Rand, 0,15 pro Sekunde (9 pro Minute). Oder ein Flare bringt es: Trag den Projektor in Material Supply als Ziel ein.
6. Der Rest läuft von allein. Der Schalter ist der Hauptschalter und steht nach dem Bau auf Ein.

## Ablauf

| Anzeige | Bedeutung |
|---|---|
| WARTET auf Material oder Reserve | braucht je 20 Sprengmischung und Titan und 40 % Reserve |
| KÜHLUNG FÜLLEN | der Reaktor bleibt aus, bis genug Kryoflüssigkeit da ist |
| FÄHRT HOCH | Strom kommt aus der Reserve |
| LÄDT DIE RESERVE | der Reaktor läuft, gibt aber noch nichts ab |
| STABIL, gibt Strom ab | die Reserve ist voll, der Überschuss geht nach außen |
| STÖRUNG, Netz getrennt | die Wärme fällt, die Insel trennt sich vom Netz |
| START ABGEBROCHEN | Material oder Reserve gingen beim Start aus |
| Notstarter lädt die Reserve | die RTG laufen |
| NOTSTARTER OHNE THORIUM | Reserve leer, Außennetz leer und kein Thorium da |
| Abgabe | so viel Strom geht gerade über die Diode nach außen |
| Noch frei | so viel könnte die Insel zusätzlich abgeben, 0 heißt voll ausgelastet |
| Tempo | 100 % normal, 150 % mit Projektor, 225 % mit Phasengewebe |
| PHASENGEWEBE FEHLT | der Projektor hat kein Phasengewebe, die Insel läuft langsamer weiter |
| Kein Projektor | der Projektor wurde gelöscht oder zerstört, die Insel läuft mit normalem Tempo weiter |
| NETZE VERBUNDEN! | eine fremde Leitung hängt an Insel oder Reserve, bitte trennen |

## Notstarter

Die beiden RTG laufen nur, wenn alles zugleich zutrifft: Der Reaktor steht, die Reserve liegt unter 50 % und das Außennetz kann sie nicht laden. Sonst sind sie abgeschaltet und verbrauchen kein Thorium.

Ganz ohne Strom ist die Reserve nach knapp 2 Minuten bei 40 %, nach knapp zweieinhalb Minuten gibt der Reaktor wieder Strom ab. Das kostet rund 24 Thorium. Sprengmischung und Titan müssen da sein.

## Gut zu wissen

- Ohne Nachschub hält ein voller Vault rechnerisch rund 12 Minuten. Titan geht zuerst aus, die Sprengmischung würde gut 17 Minuten reichen.
- Eine Diode lässt nur so viel Strom durch, wie außen verbraucht wird. Eine Energieanzeige am Außennetz sieht deshalb nie, wie viel die Insel noch könnte. Das zeigen „Abgabe“ und „Noch frei“ an der Insel. Lädt das Außennetz Batterien, zählt das als Abgabe. Ruckelt das Spiel stark, können die Werte um etwa 10 % schwanken.
- Erst ab etwa 75 % Wärme erzeugt der Reaktor mehr, als die Insel selbst braucht. Der Überschuss füllt zuerst die Reserve, danach geht er nach außen.
- Der Projektor hängt ohne Leitung am Inselnetz. Er läuft nur, wenn der Reaktor startet oder läuft, sonst verbraucht er kein Phasengewebe.
- Du kannst ihn weglassen oder löschen, etwa wenn schon eine Beschleunigungs-Maschine in der Nähe steht. Er leitet keinen Strom weiter, alle Netze bleiben verbunden. Das Feld im Mauerring danach frei lassen und keinen Stromknoten hineinbauen.
- Er beschleunigt auch Maschinen neben der Insel, bis etwa 10 Felder weit, mit Phasengewebe gut 12. Deren Verbrauch steigt mit.
- Wird der Prozessor zerstört, läuft der Reaktor weiter, aber die Reserve leert sich und die RTG verbrauchen Thorium. Nach dem Neubau übernimmt er den laufenden Reaktor.
- Nur die Wand schützt vor automatischen Verbindungen. Baust du einen Knoten ins Innere des Rings, hilft sie nicht.

## Neu in 1.1

- Anzeige „Abgabe“ und „Noch frei“.
- Strom geht nach außen, sobald die Reserve voll ist. Die 10 Sekunden Beobachtung danach sind entfallen.
- Umstieg von 1.0: Es reicht, den Code im Prozessor durch `Schlagreaktor_Insel_Projektor.mlog` zu ersetzen.

Geprüft mit den Klassen von Build 28082 in einer simulierten Welt, nicht in einem laufenden Spiel.
