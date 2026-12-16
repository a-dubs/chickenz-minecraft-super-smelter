import json
import re
from pathlib import Path


def qty(l):
    return sum(map(int, re.findall(r"count:(\d+)", l)))


rows = {}
expected = json.load(open("expected.json"))
log = Path("out").read_text()
assert "ERROR" not in log
remaining = [qty(s) for s in log.splitlines() if "REMAIN=" in s]
for s in log.splitlines():
    m = re.search(r"tt=(\d+) D=(.) G=(.) R=(.) B=(.) A=(.) pos=(.+) cart=(.*)", s)
    if not m:
        continue
    t, d, g, r, b, a, pos, ct = m.groups()
    rows[int(t)] = (int(d), int(g), int(r), int(b), int(a), pos, qty(ct))
assert len(remaining) == len(expected), (len(remaining), len(expected))
stats = []
for i, (batch, q, remainder) in enumerate(expected):
    a = 30 + 200 * i
    t = [rows[a + k] for k in range(194)]
    events = [
        next((k for k, tr in enumerate(t) if cond(tr)), None)
        for cond in [
            lambda tr: tr[5] != "[]",
            lambda tr: tr[2] == 0,
            lambda tr: tr[6] == q,
            lambda tr: tr[1] == 0,
            lambda tr: tr[4] == 1,
        ]
    ]
    k = sum(v[2] == 0 for v in t)
    print(i, batch, q, t[-1][6], remaining[i], events, k)
    assert t[-1][6] == q and remaining[i] == remainder and k == 96
    assert all(v[6] == min(q, max(0, j - 28)) for j, v in enumerate(t))
    assert t[-1][:5] == (0, 1, 1, 1, 0) and events[4] is not None
    stats.append([*events, k])
assert log.count("] p=[") == len(expected)
print(
    "Validated",
    len(stats),
    "total carts",
    sum(r[1] for r in expected),
    "items. 18 full-box departures",
    [(200 * i + s[4]) for i, s in enumerate(stats[-18:])],
)
