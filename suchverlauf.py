# KI-GENERIERT: vollständige Datei erstellt von Claude Opus 5.6 (Anthropic), 30.12.2026.
"""Zeichnet auf, wie sich SA mit beiden Startlösungen Schritt für Schritt entwickelt.

Nur nötig, um suchverlauf.csv und aufholen.csv neu zu erzeugen (etwa 2 bis 6 Minuten).
Aufruf: python3 suchverlauf.py <SALBP-2_Bachelorarbeit/salbp_2/src> <Ordner mit .alb-Dateien> [Ausgabeordner]
SA selbst bleibt unverändert, es wird nur mitgeschrieben. Seed und m wie in der Arbeit.
"""
import csv
import random
import sys
from multiprocessing import Pool
from pathlib import Path
from statistics import median

sys.path.insert(0, sys.argv[1])
import salbp_2.solvers.sa_solver as sa
from salbp_2.data.parser import parse_folder
from salbp_2.data.utils import convert_predeccessor, convert_successors
from salbp_2.solvers.random_solver import random_solver
from salbp_2.solvers.rpw_solver import rpw_solver

M, SEED = 7, 42
PUNKTE = [0, 1, 2, 5, 10, 20, 30, 50, 75, 100, 150, 200, 300, 400, 500, 700, 1000, 1500, 2000] + list(range(3000, 22001, 1000))
nachbar = sa.shift_neighbor


def verlauf(start, zeiten, pred, succ, rng):
    """Taktzeit vor jedem Schritt: aktuelle Lösung und beste Lösung bisher."""
    aktuell, letzte = [], [None, None]

    def ziel(loesung):
        letzte[:] = [loesung, sa.objective(loesung, zeiten)]
        return letzte[1]

    def beobachtet(loesung, *rest):
        # Ist die letzte bewertete Lösung jetzt die aktuelle, wurde sie angenommen.
        aktuell.append(letzte[1] if loesung == letzte[0] else aktuell[-1])
        return nachbar(loesung, *rest)

    sa.shift_neighbor = beobachtet
    _, ende = sa.simulated_annealing(start, ziel, pred, succ, M, rng)
    bestes = []
    for c in aktuell:
        bestes.append(min(c, bestes[-1]) if bestes else c)
    return aktuell, bestes, ende


def erster(werte, grenze):
    """Erster Schritt, an dem der Wert die Grenze erreicht, sonst leer."""
    return next((i for i, c in enumerate(werte) if c <= grenze), "")


def job(inst):
    rng, zeiten = random.Random(SEED), inst.task_time
    succ, pred = convert_successors(inst.precedence), convert_predeccessor(inst.precedence)
    c_rpw, a_rpw = rpw_solver(inst, M)
    _, a_zuf = random_solver(pred, zeiten, M, SEED)
    akt_r, best_r, ende_r = verlauf(sa.list_to_dict(a_rpw), zeiten, pred, succ, rng)
    akt_z, best_z, ende_z = verlauf(sa.list_to_dict(a_zuf), zeiten, pred, succ, rng)
    kurven = [[(k[i] / c_rpw - 1) * 100 for i in PUNKTE] for k in (best_r, best_z, akt_r, akt_z)]
    return ([inst.name, len(akt_r), len(akt_z), ende_r, ende_z,
             erster(best_z, c_rpw * 1.05), erster(best_z, c_rpw)], kurven)


if __name__ == "__main__":
    aus = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).parent / "ergebnisse"
    with Pool(4) as pool:
        alle = pool.map(job, parse_folder(sys.argv[2]))
    bis_5 = [z[5] for z, _ in alle if z[5] != ""]
    bis_start = [z[6] for z, _ in alle if z[6] != ""]
    kennzahlen = [
        ("Instanzen", len(alle)),
        ("Schritte pro SA-Lauf mit RPW-Start", max(z[1] for z, _ in alle)),
        ("Schritte pro SA-Lauf mit Zufallsstart", max(z[2] for z, _ in alle)),
        ("Zufallsstart: Schritte bis höchstens 5 % über RPW-Start (Median)", int(median(bis_5))),
        ("Zufallsstart: Instanzen, die den Wert des RPW-Starts erreichen", len(bis_start)),
        ("Zufallsstart: Schritte bis zum Wert des RPW-Starts (Median dieser Instanzen)", int(median(bis_start))),
    ]
    with open(aus / "aufholen.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("kennzahl", "wert")] + kennzahlen)
    # Mittel über alle Instanzen, in Prozent über der RPW-Startlösung
    with open(aus / "suchverlauf.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["schritt", "bestes_rpw", "bestes_zufall", "aktuell_rpw", "aktuell_zufall"])
        for i, schritt in enumerate(PUNKTE):
            w.writerow([schritt] + [f"{sum(k[j][i] for _, k in alle) / len(alle)+ 0:.2f}" for j in range(4)])
