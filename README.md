# evaluation_bachelor_thesis_salbp2

Auswertung zur Bachelorarbeit: Simulated Annealing (SA) für SALBP-2 mit RPW-Start und mit Zufallsstart.
525 Otto-Instanzen, n = 50, m = 7 Stationen.

## Starten

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab auswertung.ipynb
```

Dann im Menü **Run → Run All Cells**. Die Diagramme landen in `abbildungen/` (PDF für LaTeX und PNG).

## Inhalt

| Datei | Inhalt |
|---|---|
| `auswertung.ipynb` | rechnet die ganze Auswertung, auch den Wilcoxon-Test (Abschnitt 9) |
| `ergebnisse/raw_results.json` | Export des Experiments vom 14.12.2026, Seed 42 (unverändert) |
| `ergebnisse/alle_instanzen_seed1.csv` | alle 525 Instanzen noch einmal mit Seed 1 (29.12.2026) |
| `ergebnisse/mehrere_seeds.csv` | sechs extreme Instanzen mit Seed 42 und Seeds 1 bis 20 |
| `ergebnisse/laufzeiten.csv` | mittlere Laufzeit pro Schritt über 525 Instanzen, 4 Läufe parallel |
| `ergebnisse/suchverlauf.csv` | mittlere Taktzeit nach jedem Abschnitt von SA, alle 525 Instanzen, Seed 42 |
| `ergebnisse/aufholen.csv` | wann der Zufallsstart den RPW-Start einholt |
| `mehrere_seeds.py` | erzeugt `mehrere_seeds.csv` neu, braucht den Code des Experiments |
| `suchverlauf.py` | erzeugt `suchverlauf.csv` und `aufholen.csv` neu, braucht den Code des Experiments und alle Instanzen |
| `daten/` | die sechs Instanzen für `mehrere_seeds.py` |

Der Code des Experiments liegt in [SALBP-2_Bachelorarbeit](https://github.com/ZacUpshure/SALBP-2_Bachelorarbeit).

## KI-Kennzeichnung

Der Code in diesem Repository (Notebook, `mehrere_seeds.py` und `suchverlauf.py`) und diese README wurden vom 29. bis 31.12.2026 von
Claude Opus 5.6 (Anthropic) auf Anweisung des Autors erstellt.
