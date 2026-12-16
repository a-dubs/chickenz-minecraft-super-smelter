import json
import math

from proto import at, func, test, tickend
from rig import press, supply, trace

test(8500)
at(3, "place template smelt:copy ~-4 ~-1 ~-1")
n = 0
checks = []
for batch in [97] * 10 + [1, 37, 95, 96, 193, 1728]:
    a = 30 + n * 200
    at(a - 4, "say SOURCE " + str(batch))
    supply(a - 3, batch, min(9, 1 + batch // 96))
    left = batch
    loads = math.ceil(batch / 96) if batch != 97 else 1
    for idx in range(loads):
        a = 30 + n * 200
        if idx and idx % 9 == 0:
            at(
                a - 3,
                "data modify block ~ ~ ~-1 Items set value ["
                + ",".join(
                    "{Slot:" + str(i) + 'b,id:"minecraft:hopper_minecart",count:1}'
                    for i in range(9)
                )
                + "]",
            )
        press(a)
        at(a, "say TRIAL " + str(n))
        at(a + 193, "execute as @e[type=hopper_minecart] run function smelt:log")
        at(a + 193, "function smelt:count")
        at(a + 193, "function smelt:box with storage smelt:state b")
        at(a + 195, "kill @e[type=hopper_minecart]")
        at(a + 196, "kill @e[type=item]")
        take = min(96, left)
        left -= take
        checks.append([batch, take, left])
        n += 1
func(
    "count",
    ["scoreboard players set #total timer 0"]
    + [
        cmd
        for sl in range(27)
        for cmd in [
            f"execute store result score #slot timer run data get block ~ ~2 ~ Items[{sl}].count",
            "scoreboard players operation #total timer += #slot timer",
        ]
    ]
    + [
        "execute store result storage smelt:state b.n int 1 run scoreboard players get #total timer"
    ],
)
func("box", ["$say REMAIN=count:$(n)"])
trace("25.." + str(a + 194))
tickend(a + 230)
json.dump(checks, open("expected.json", "w"))
