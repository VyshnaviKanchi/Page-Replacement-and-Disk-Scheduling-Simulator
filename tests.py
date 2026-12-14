"""Sanity tests against well-known textbook results. Run: python tests.py"""
import page_replacement as pr
import disk_scheduling as ds
import generators as gen

# --- Page replacement -------------------------------------------------------
# Classic 20-reference string (Silberschatz), 3 frames: FIFO 15, LRU 12, Optimal 9
REFS_20 = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
res = pr.run_all(REFS_20, 3)
assert res["FIFO"]["faults"] == 15, res["FIFO"]["faults"]
assert res["LRU"]["faults"] == 12, res["LRU"]["faults"]
assert res["Optimal"]["faults"] == 9, res["Optimal"]["faults"]

# Belady's anomaly: FIFO gets WORSE with more frames on this string (9 -> 10)
BELADY = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
assert pr.fifo(BELADY, 3)["faults"] == 9
assert pr.fifo(BELADY, 4)["faults"] == 10
# LRU and Optimal never show the anomaly
assert pr.lru(BELADY, 3)["faults"] == 10 and pr.lru(BELADY, 4)["faults"] == 8
assert pr.optimal(BELADY, 3)["faults"] == 7 and pr.optimal(BELADY, 4)["faults"] == 6

# Optimal is a lower bound for every frame count on random inputs
for seed in range(30):
    refs = gen.random_reference_string(40, 8, seed)
    for f in range(1, 7):
        o = pr.optimal(refs, f)["faults"]
        assert o <= pr.fifo(refs, f)["faults"]
        assert o <= pr.lru(refs, f)["faults"]

# hits + faults == number of references; frames never exceed capacity
for r in res.values():
    assert r["hits"] + r["faults"] == len(REFS_20)
    assert all(len(s["frames"]) <= 3 for s in r["steps"])

# --- Disk scheduling --------------------------------------------------------
# Classic example: queue 98 183 37 122 14 124 65 67, head 53, disk 0..199
Q = [98, 183, 37, 122, 14, 124, 65, 67]
d = ds.run_all(Q, 53, 200, "down")
assert d["FCFS"]["total"] == 640, d["FCFS"]["total"]
assert d["SSTF"]["total"] == 236, d["SSTF"]["total"]
assert d["SCAN"]["total"] == 236, d["SCAN"]["total"]       # down first: 53->0, then ->183
assert ds.scan(Q, 53, 200, "up")["total"] == 331            # up first: 53->199, then ->14

# every request is served exactly once by every algorithm
for r in d.values():
    visited = [c for c in r["order"][1:] if c in Q]
    assert sorted(set(visited)) == sorted(set(Q))

print("All tests passed.")
