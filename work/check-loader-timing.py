"""Check a slope loader GameTest tick trace, independent of any scheduled clock.

With no path, verify the saved 35-load baseline in loader-test-evidence.zip.
Pass a new log and --loads N to check another run. Record once per game tick,
including an idle sample before pickup and a sample after the last exit pulse.
The monitor reads R (activator powered), G (stop in place), A (exit detector),
cart position and container contents from the same lines as the original rig.
Use the bay cart for inventory sampling if other carts are in the test world.
Run ordinary transitions and automatic box swaps as separate test cases.
Inventory totals, shell routing and the box-break interlock need their own tests.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys
from zipfile import ZipFile

TARGET = 200
LOAD = 96
BUDGET = TARGET - LOAD
TRACE = re.compile(
    r"\btt=(\d+) D=[01] G=([01]) R=([01]) B=[01] A=([01]) "
    r"pos=\[([^\]]*)\] cart=\[(.*)\]$"
)


@dataclass(frozen=True)
class Tick:
    t: int
    closed: bool
    off: bool  # pickup disabled because the activator rail is powered
    detector: bool
    cart: bool
    count: int


def samples(text):
    rows = []
    for match in map(TRACE.search, text.splitlines()):
        if not match:
            continue
        t, gate, powered, detector, pos, items = match.groups()
        if rows and int(t) != rows[-1].t + 1:
            raise ValueError(f"nonconsecutive trace at tick {t}")
        count = sum(map(int, re.findall(r"count:(\d+)", items)))
        rows.append(Tick(int(t), gate == "1", powered == "1",
                         detector == "1", bool(pos), count))
    if not rows or not rows[0].off or rows[0].detector or not rows[-1].off:
        raise ValueError("missing or incomplete trace, include idle samples at both ends")
    return rows


def measure(rows, expected):
    starts, stops, exits = [], [], []
    for before, current in zip(rows, rows[1:]):
        if before.off and not current.off:
            starts.append(current.t)
        if not before.off and current.off:
            stops.append(current.t)
        if not before.detector and current.detector:
            exits.append(current.t)
    if len(starts) < 2 or len(starts) != len(stops) or len(starts) != len(exits):
        raise ValueError(f"expected paired windows and detector edges, got "
                         f"{len(starts)} starts, {len(stops)} stops, {len(exits)} exits")
    if expected is not None and len(starts) != expected:
        raise ValueError(f"expected {expected} pickups, found {len(starts)}")
    by_tick = {r.t: r for r in rows}
    for i, (first, stop, exit_tick) in enumerate(zip(starts, stops, exits)):
        if stop - first != LOAD:
            raise ValueError(f"window {i+1} enabled for {stop-first} ticks")
        if not stop < exit_tick or (i+1 < len(starts) and exit_tick >= starts[i+1]):
            raise ValueError(f"detector out of sequence at load {i+1}")
        row, prev = by_tick[first], by_tick[first-1]
        if prev.count or row.count != 1 or not row.cart or row.detector:
            raise ValueError(f"first pickup did not coincide with opening at {first}")
        for t in range(first, stop):
            if not by_tick[t].closed or not by_tick[t].cart:
                raise ValueError(f"gate or cart left during pickup at tick {t}")
        if by_tick[stop].count != by_tick[stop-1].count:
            raise ValueError(f"inventory changed on cutoff at tick {stop}")
    return [(starts[i+1]-stops[i], exits[i]-stops[i], exits[i+1]-exits[i])
            for i in range(len(starts)-1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", type=Path)
    parser.add_argument("--loads", type=int, help="fail if a planned launch is missing")
    args = parser.parse_args()
    if args.log:
        text = args.log.read_text()
    else:
        with ZipFile(Path(__file__).with_name("loader-test-evidence.zip")) as archive:
            text = archive.read("accepted.log").decode()
        if args.loads is None:
            args.loads = 35
    gaps = measure(samples(text), args.loads)
    print("All times in game ticks. Gap runs from pickup cutoff to next first item.")
    print("Transition   To detector   After detection   Gap   Spare   Exit spacing")
    for i, (gap, clear, spacing) in enumerate(gaps, start=1):
        print(f"{i:3} -> {i+1:2} {clear:13} {gap-clear:17} {gap:5} "
              f"{BUDGET-gap:7} {spacing:14}")
    late = sum(gap > BUDGET for gap, _, _ in gaps)
    drift = sum(space != TARGET for _, _, space in gaps)
    print(f"{len(gaps)} transitions, worst gap {max(g[0] for g in gaps)}/{BUDGET}, "
          f"{late} over budget, {drift} off the {TARGET}-tick cadence.")
    return int(bool(late or drift))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError) as exc:
        sys.exit(f"Trace check failed — {exc}")
