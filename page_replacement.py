"""Page replacement algorithms: FIFO, LRU and Optimal.

Every function takes a reference string (list of ints) and a number of frames
and returns a dict:
    {
      "name":   algorithm name,
      "faults": total page faults,
      "hits":   total hits,
      "steps":  list of dicts, one per reference:
                {"ref": page, "frames": [...], "hit": bool, "evicted": page or None}
    }
"""
from collections import deque


def _result(name, steps):
    faults = sum(1 for s in steps if not s["hit"])
    return {"name": name, "faults": faults, "hits": len(steps) - faults, "steps": steps}


def fifo(refs, frames):
    """First-In-First-Out: evict the page that has been in memory the longest."""
    memory = []          # pages currently in frames (in load order)
    queue = deque()      # arrival order of pages
    steps = []
    for page in refs:
        evicted = None
        hit = page in memory
        if not hit:
            if len(memory) < frames:
                memory.append(page)
            else:
                evicted = queue.popleft()
                memory[memory.index(evicted)] = page   # new page takes the freed frame
            queue.append(page)
        steps.append({"ref": page, "frames": memory.copy(), "hit": hit, "evicted": evicted})
    return _result("FIFO", steps)


def lru(refs, frames):
    """Least Recently Used: evict the page whose last use is oldest."""
    memory = []
    last_used = {}       # page -> index of its most recent reference
    steps = []
    for i, page in enumerate(refs):
        evicted = None
        hit = page in memory
        if not hit:
            if len(memory) < frames:
                memory.append(page)
            else:
                evicted = min(memory, key=lambda p: last_used[p])
                memory[memory.index(evicted)] = page
        last_used[page] = i
        steps.append({"ref": page, "frames": memory.copy(), "hit": hit, "evicted": evicted})
    return _result("LRU", steps)


def optimal(refs, frames):
    """Optimal (Belady's MIN): evict the page whose next use is farthest in the future.

    Needs the whole future, so it cannot be built in a real OS. It is the
    lower bound that other algorithms are compared against.
    """
    memory = []
    steps = []
    for i, page in enumerate(refs):
        evicted = None
        hit = page in memory
        if not hit:
            if len(memory) < frames:
                memory.append(page)
            else:
                future = refs[i + 1:]

                def next_use(p):
                    # pages never used again are the best victims (infinite distance)
                    return future.index(p) if p in future else float("inf")

                evicted = max(memory, key=next_use)   # ties: first one in frame order
                memory[memory.index(evicted)] = page
        steps.append({"ref": page, "frames": memory.copy(), "hit": hit, "evicted": evicted})
    return _result("Optimal", steps)


ALGORITHMS = {"FIFO": fifo, "LRU": lru, "Optimal": optimal}


def run_all(refs, frames):
    """Run all three algorithms on the same input. Returns {name: result}."""
    return {name: fn(refs, frames) for name, fn in ALGORITHMS.items()}


def faults_vs_frames(refs, max_frames):
    """Page faults for every algorithm for frame counts 1..max_frames.

    Returns {name: [faults for 1 frame, faults for 2 frames, ...]}.
    """
    table = {name: [] for name in ALGORITHMS}
    for f in range(1, max_frames + 1):
        for name, fn in ALGORITHMS.items():
            table[name].append(fn(refs, f)["faults"])
    return table
