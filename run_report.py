"""Runs the experiments without the UI and saves charts to ./outputs.

    python run_report.py

Useful as a backup if Streamlit is not available, and for the screenshots/analysis
in your write-up. Prints the numbers you can quote.
"""
import os

import charts
import disk_scheduling as ds
import generators as gen
import page_replacement as pr

OUT = "outputs"
os.makedirs(OUT, exist_ok=True)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=150)
    print("saved", os.path.join(OUT, name))


# ---- Page replacement experiments ------------------------------------------
experiments = {
    "textbook": [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1],
    "belady": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
    "random": gen.random_reference_string(60, 10, seed=1),
    "locality": gen.locality_reference_string(60, 10, seed=1),
}

print("\n=== Page faults (3 frames) ===")
print(f"{'input':10}" + "".join(f"{n:>9}" for n in pr.ALGORITHMS))
for label, refs in experiments.items():
    res = pr.run_all(refs, 3)
    print(f"{label:10}" + "".join(f"{r['faults']:>9}" for r in res.values()))
    save(charts.page_faults_bar(res), f"faults_{label}.png")
    save(charts.faults_vs_frames_line(pr.faults_vs_frames(refs, 8)), f"faults_vs_frames_{label}.png")

print("\n=== Faults vs frames on the Belady string (FIFO gets worse 3 -> 4) ===")
for name, vals in pr.faults_vs_frames(experiments["belady"], 6).items():
    print(f"{name:8}", vals)

# ---- Disk scheduling experiments ------------------------------------------
print("\n=== Total seek distance ===")
disk_inputs = {
    "textbook": ([98, 183, 37, 122, 14, 124, 65, 67], 53),
    "random": (gen.random_disk_requests(20, 200, seed=3), 100),
}
print(f"{'input':10}" + "".join(f"{n:>9}" for n in ("FCFS", "SSTF", "SCAN-up", "SCAN-down")))
for label, (reqs, head) in disk_inputs.items():
    up = ds.run_all(reqs, head, 200, "up")
    down = ds.scan(reqs, head, 200, "down")
    print(f"{label:10}{up['FCFS']['total']:>9}{up['SSTF']['total']:>9}"
          f"{up['SCAN']['total']:>9}{down['total']:>9}")
    save(charts.seek_bar(up), f"seek_{label}.png")
    for name, r in up.items():
        save(charts.head_path(r), f"path_{label}_{name}.png")
