"""Input generators. All take a seed so results are reproducible."""
import random


def random_reference_string(length=20, num_pages=10, seed=42):
    """Uniformly random page references in 0..num_pages-1."""
    rng = random.Random(seed)
    return [rng.randrange(num_pages) for _ in range(length)]


def locality_reference_string(length=20, num_pages=10, seed=42, working_set=3, p_local=0.8):
    """References with temporal locality.

    With probability p_local the next page comes from a small 'working set'
    that drifts over time; otherwise it is a random page. LRU does much
    better than FIFO on this kind of input.
    """
    rng = random.Random(seed)
    base = rng.randrange(num_pages)
    refs = []
    for _ in range(length):
        if rng.random() < 0.1:                       # working set drifts occasionally
            base = rng.randrange(num_pages)
        if rng.random() < p_local:
            refs.append((base + rng.randrange(working_set)) % num_pages)
        else:
            refs.append(rng.randrange(num_pages))
    return refs


def random_disk_requests(count=10, disk_size=200, seed=42):
    """Random cylinder requests in 0..disk_size-1."""
    rng = random.Random(seed)
    return [rng.randrange(disk_size) for _ in range(count)]


def parse_int_list(text):
    """Parse '7 0 1, 2 0' (spaces and/or commas) into [7, 0, 1, 2, 0]."""
    return [int(tok) for tok in text.replace(",", " ").split()]
