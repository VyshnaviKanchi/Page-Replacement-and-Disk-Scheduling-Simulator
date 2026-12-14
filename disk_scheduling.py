"""Disk scheduling algorithms: FCFS, SSTF and SCAN.

Every function takes a list of cylinder requests and the starting head
position and returns a dict:
    {
      "name":  algorithm name,
      "order": cylinders the head visits, in order, starting at the initial head,
      "moves": distance moved at each step,
      "total": total seek distance (sum of moves),
    }
"""


def _result(name, order):
    moves = [abs(b - a) for a, b in zip(order, order[1:])]
    return {"name": name, "order": order, "moves": moves, "total": sum(moves)}


def fcfs(requests, head, disk_size=200):
    """First Come First Served: serve requests in arrival order."""
    return _result("FCFS", [head] + list(requests))


def sstf(requests, head, disk_size=200):
    """Shortest Seek Time First: always go to the closest pending request.

    Can starve requests far from the head if new close ones keep arriving.
    """
    pending = list(requests)
    order = [head]
    current = head
    while pending:
        nearest = min(pending, key=lambda r: abs(r - current))   # ties: earliest in queue
        pending.remove(nearest)
        order.append(nearest)
        current = nearest
    return _result("SSTF", order)


def scan(requests, head, disk_size=200, direction="up"):
    """SCAN (elevator): sweep in one direction to the disk end, then reverse.

    direction: "up" (towards the highest cylinder) or "down" (towards 0).
    The head really travels to the end of the disk (0 or disk_size-1) before
    reversing, which is what distinguishes SCAN from LOOK.
    """
    lower = sorted(r for r in requests if r < head)
    upper = sorted(r for r in requests if r >= head)
    last = disk_size - 1
    if direction == "up":
        order = [head] + upper
        if lower:
            order += [last] if (not upper or upper[-1] != last) else []
            order += lower[::-1]
    else:
        order = [head] + lower[::-1]
        if upper:
            order += [0] if (not lower or lower[0] != 0) else []
            order += upper
    return _result(f"SCAN ({direction})", order)


ALGORITHMS = {"FCFS": fcfs, "SSTF": sstf, "SCAN": scan}


def run_all(requests, head, disk_size=200, direction="up"):
    """Run all three algorithms on the same input. Returns {name: result}."""
    return {
        "FCFS": fcfs(requests, head, disk_size),
        "SSTF": sstf(requests, head, disk_size),
        "SCAN": scan(requests, head, disk_size, direction),
    }
