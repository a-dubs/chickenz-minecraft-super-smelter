import json
from pathlib import Path

from nbtlib import Byte, Compound, File, Int, List, String

base = Path("packs/smelt")
d = base / "data/smelt"
for n in ["function", "structure", "test_instance"]:
    (d / n).mkdir(parents=True, exist_ok=True)
(base / "pack.mcmeta").write_text(
    json.dumps(
        dict(
            pack=dict(
                description="Furnace loading tests",
                min_format=[94, 1],
                max_format=[94, 1],
            )
        )
    )
)


def func(n, cmds):
    (d / "function" / (n + ".mcfunction")).write_text("\n".join(cmds) + "\n")


def test(max_ticks=270):
    (d / "test_instance/bench.json").write_text(
        json.dumps(
            dict(
                type="minecraft:block_based",
                environment="minecraft:default",
                structure="smelt:bench",
                max_ticks=max_ticks,
                setup_ticks=2,
                required=True,
            )
        )
    )
    pal = []
    blocks = []

    def block(pos, name, props, tag):
        pal.append(
            Compound(
                Name=String("minecraft:" + name),
                Properties=Compound({k: String(v) for k, v in props.items()}),
            )
        )
        blocks.append(
            Compound(
                pos=List[Int](pos),
                state=Int(len(pal) - 1),
                nbt=Compound(id=String("minecraft:" + name), **tag),
            )
        )

    for p, mode in [((1, 1, 1), "start"), ((1, 1, 3), "accept")]:
        block(
            p,
            "test_block",
            dict(mode=mode),
            dict(mode=String(mode), message=String("")),
        )
    block(
        (2, 1, 1),
        "command_block",
        dict(facing="east", conditional="false"),
        dict(
            Command=String("execute positioned ~6 ~4 ~12 run function smelt:start"),
            auto=Byte(0),
            TrackOutput=Byte(1),
        ),
    )
    File(
        dict(
            DataVersion=Int(4671),
            size=List[Int]([32, 12, 28]),
            palette=List[Compound](pal),
            blocks=List[Compound](blocks),
            entities=List[Compound](),
        ),
        gzipped=True,
    ).save(d / "structure/bench.nbt")


test()
start = [
    "say LOADER INITIALIZED",
    "scoreboard objectives add timer dummy",
    "scoreboard players set #t timer 0",
    'summon minecraft:marker ~ ~ ~ {Tags:["root"]}',
    "schedule function smelt:run 1t",
]
func("run", ["execute at @e[type=marker,tag=root,limit=1] run function smelt:tick"])
tick = ["scoreboard players add #t timer 1"]


def at(t, cmd):
    tick.append("execute if score #t timer matches " + str(t) + " run " + cmd)


def setb(t, x, y, z, b):
    at(t, f"setblock ~{x} ~{y} ~{z} {b}")


def tickend(end=189):
    at(end, "setblock ~-7 ~-4 ~-9 redstone_block")
    at(".." + str(end - 1), "schedule function smelt:run 1t")
    func("tick", tick)
    func("start", start)


func(
    "log",
    [
        "data modify storage smelt:state cur set from entity @s",
        "function smelt:print with storage smelt:state cur",
    ],
)
func("print", ["$say p=$(Pos) enabled=$(Enabled) contents=$(Items)"])
