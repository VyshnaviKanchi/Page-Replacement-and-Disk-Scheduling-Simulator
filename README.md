# Page Replacement and Disk Scheduling Simulator

A simulator that compares **FIFO, LRU and Optimal** page replacement and
**FCFS, SSTF and SCAN** disk scheduling on the same inputs, with step-by-step
output and comparison charts.

Topics: Operating Systems (memory management, disk scheduling), DSA (queues, sorting, greedy choice).

## How to run

```bash
pip install -r requirements.txt
python tests.py            # checks the algorithms against textbook answers
streamlit run app.py       # interactive simulator in the browser
python run_report.py       # no UI: prints result tables, saves charts to ./outputs
```

## Project structure

| File | What it does |
|---|---|
| `page_replacement.py` | FIFO, LRU, Optimal. Each returns faults, hits and a step-by-step trace |
| `disk_scheduling.py` | FCFS, SSTF, SCAN. Each returns the head path and total seek distance |
| `generators.py` | Seeded generators: random and locality-based reference strings, random disk requests |
| `charts.py` | matplotlib charts (faults bar, faults vs frames, seek bar, head path) |
| `app.py` | Streamlit UI with two tabs: Page replacement and Disk scheduling |
| `run_report.py` | Runs the experiments without the UI and saves charts |
| `tests.py` | Verifies results against known textbook values |

## Features

- Inputs: textbook example, seeded random, random with locality, or your own custom string/queue.
- Step-by-step table for each page algorithm: frame contents after every reference, HIT or FAULT, and which page was evicted.
- Comparison charts: page faults per algorithm, page faults vs number of frames, total seek distance, and head movement path per disk algorithm.
- All random inputs use a seed, so every result can be reproduced.

## How the algorithms work

**Page replacement**
- **FIFO**: evict the page that has been in memory longest (queue).
- **LRU**: evict the page not used for the longest time (tracks last use).
- **Optimal**: evict the page whose next use is farthest in the future. Needs future knowledge, so it is only a benchmark.

**Disk scheduling**
- **FCFS**: serve requests in arrival order.
- **SSTF**: always serve the closest pending request (greedy).
- **SCAN**: move in one direction to the end of the disk serving requests on the way, then reverse.

## Verification

`tests.py` checks:
- The classic 20-reference string with 3 frames: FIFO 15, LRU 12, Optimal 9 faults.
- Belady's anomaly on `1 2 3 4 1 2 5 1 2 3 4 5`: FIFO has 9 faults with 3 frames but 10 with 4.
- Optimal never has more faults than FIFO or LRU on 30 random inputs across 1 to 6 frames.
- Disk example (queue `98 183 37 122 14 124 65 67`, head 53, disk 0 to 199): FCFS 640, SSTF 236, SCAN 236 (towards 0 first) or 331 (towards 199 first).

## Results and analysis

Results from `python run_report.py` (3 frames):

| Input | FIFO | LRU | Optimal |
|---|---|---|---|
| Textbook (20 refs) | 15 | 12 | 9 |
| Belady string (12 refs) | 9 | 10 | 7 |
| Random (60 refs, seed 1) | 42 | 42 | 31 |
| Locality (60 refs, seed 1) | 25 | 24 | 17 |

| Input | FCFS | SSTF | SCAN (up) | SCAN (down) |
|---|---|---|---|---|
| Textbook queue, head 53 | 640 | 236 | 331 | 236 |
| 20 random requests, head 100 | 1430 | 275 | 295 | 283 |

**Page replacement**
- Optimal is always best, as expected, since it is the theoretical minimum. It cannot be implemented in a real OS because it needs the future reference string.
- LRU beat FIFO on the textbook string (12 vs 15), but on the other inputs here the gap was small or zero (42 vs 42 on random, 24 vs 25 on locality). LRU's advantage depends on the input having strong locality. My generated locality strings were only mildly local, so try a larger `p_local` or a smaller working set to see a bigger gap.
- Belady's anomaly: on the Belady string FIFO got worse when going from 3 to 4 frames (9 to 10 faults). LRU and Optimal are stack algorithms and never do this.
- More frames generally means fewer faults, with diminishing returns. Once frames cover all distinct pages, only the compulsory (first-use) faults remain.

**Disk scheduling**
- FCFS is simplest and fair but has by far the highest seek distance (640 vs 236 on the textbook queue).
- SSTF gave the lowest totals here, but it is greedy and can starve requests far from the head when new nearby requests keep arriving.
- SCAN gives bounded waiting (no starvation) and is close to SSTF in total distance. Its total depends on the starting direction (331 vs 236 on the textbook queue) and on where the head starts, because it travels all the way to the disk end.

## Limitations

- SCAN always goes to the physical end of the disk (LOOK and C-SCAN are not included).
- The disk model counts only seek distance, not rotational latency or transfer time.
- SSTF breaks ties by queue order.
