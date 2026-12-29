# KI-GENERIERT: vollständige Datei erstellt von Claude Opus 5.6 (Anthropic), 29.12.2026.
"""Rechnet die sechs extremsten Instanzen mit 20 weiteren Seeds und misst Laufzeiten.

Nur nötig, um ergebnisse/mehrere_seeds.csv neu zu erzeugen (etwa 2 Minuten).
Das Notebook liest die fertige Datei.

Aufruf:  python3 mehrere_seeds.py <Pfad zu SALBP-2_Bachelorarbeit/salbp_2/src>
Nutzt die unveränderten Verfahren aus dem Code der Arbeit, Ablauf wie in run_experiment.
Pro Lauf bestimmt der Seed den Zufallsstart und beide SA-Läufe.
"""
import csv
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import numpy as np
from salbp_2.data.parser import parse
from salbp_2.data.utils import convert_predeccessor, convert_successors
from salbp_2.solvers.random_solver import random_solver
from salbp_2.solvers.rpw_solver import rpw_solver
from salbp_2.solvers.sa_solver import list_to_dict, objective, simulated_annealing

HIER = Path(__file__).parent
M = 7
INSTANZEN = [452, 503, 269, 474, 129, 509]
SEEDS = [42] + list(range(1, 21))        # 42 = Lauf aus der Arbeit


def lauf(inst, seed):
    rng, zeiten = random.Random(seed), inst.task_time
    succ, pred = convert_successors(inst.precedence), convert_predeccessor(inst.precedence)
    ziel = lambda loesung: objective(loesung, zeiten)
    t = [time.perf_counter()]
    c_rpw, a_rpw = rpw_solver(inst, M); t.append(time.perf_counter())
    c_zuf, a_zuf = random_solver(pred, zeiten, M, seed); t.append(time.perf_counter())
    _, sa_rpw = simulated_annealing(list_to_dict(a_rpw), ziel, pred, succ, M, rng); t.append(time.perf_counter())
    _, sa_zuf = simulated_annealing(list_to_dict(a_zuf), ziel, pred, succ, M, rng); t.append(time.perf_counter())
    return [c_rpw, c_zuf, sa_rpw, sa_zuf, (sa_zuf - sa_rpw) / sa_zuf * 100] + [(b - a) * 1000 for a, b in zip(t, t[1:])]


werte = {}
with open(HIER / "ergebnisse" / "mehrere_seeds.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["instanz", "seed", "start_rpw", "start_zufall", "sa_rpw", "sa_zufall", "differenz_prozent",
                "ms_rpw", "ms_zufall", "ms_sa_rpw", "ms_sa_zufall"])
    for k in INSTANZEN:
        inst = parse(HIER / "daten" / f"instance_n=50_{k}.alb")
        for s in SEEDS:
            r = lauf(inst, s)
            werte[k, s] = r[4]
            w.writerow([k, s] + r[:4] + [round(x, 2) for x in r[4:]])
        neu = np.array([werte[k, s] for s in SEEDS[1:]])
        print(f"{k}: Seed 42 = {werte[k, 42]:+.2f} | 20 Seeds: Mittel {neu.mean():+.2f}, "
              f"min {neu.min():+.2f}, max {neu.max():+.2f}, RPW besser {sum(neu > 0)}, schlechter {sum(neu < 0)}")
