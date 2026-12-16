from proto import at, func, setb, test, tickend

layout = {}


def block(x, y, z, b):
    assert (x, y, z) not in layout, (x, y, z, b)
    layout[(x, y, z)] = b


def base(x, z, b, color="light_gray"):
    block(x, -1, z, color + "_concrete")
    block(x, 0, z, b)


def rep(x, z, dir, delay=4, col="orange"):
    rev = {"n": "south", "s": "north", "e": "west", "w": "east"}
    base(x, z, f"repeater[facing={rev[dir]},delay={delay}]", col)


def wire(x, z, col="orange"):
    base(x, z, "redstone_wire", col)


button = "stone_button[face=floor,facing=south,powered=false]"
base(-4, -1, button, "lime")
wire(-3, -1, "lime")
wire(-2, -1, "lime")
rep(-1, -1, "e", 1, "lime")
base(0, -1, "dispenser[facing=south]", "lime")
rep(-4, 0, "s", 4, "cyan")
rep(-4, 1, "s", 4, "cyan")
for x in [-4, -2]:
    wire(x, 2, "cyan")
rep(-3, 2, "e", 4, "cyan")
rep(-1, 2, "e", 1, "cyan")
for z in range(3, 10):
    rep(-2, z, "s")
for x in [-2, -1, 0]:
    wire(x, 10)
for z in range(5, 10):
    rep(0, z, "n")
for x in [0, 1, 2]:
    wire(x, 4)
rep(0, 3, "n", 1, "cyan")
rep(2, 3, "n", 4, "yellow")
base(0, 2, "waxed_copper_bulb[lit=true]", "cyan")
base(0, 1, "comparator[facing=south]", "cyan")
base(2, 2, "yellow_concrete", "yellow")
block(2, 1, 2, "redstone_torch")
block(1, 1, 1, "polished_andesite")
block(1, 1, 2, "sticky_piston[facing=north]")
base(-1, 0, "polished_andesite")
block(-1, 1, 0, "rail[shape=east_west]")
base(0, 0, "activator_rail[shape=ascending_west]", "cyan")
block(0, 2, 0, "purple_shulker_box")
for x in range(1, 13):
    block(
        x,
        -1,
        0,
        "redstone_block"
        if x == 3
        else ("lime_concrete" if x == 6 else "light_gray_concrete"),
    )
    block(
        x,
        0,
        0,
        (
            "powered_rail"
            if x <= 5 or x >= 9
            else ("detector_rail" if x == 6 else "rail")
        )
        + "[shape=east_west]",
    )
block(13, 0, 0, "polished_andesite")
block(13, -1, 0, "light_gray_concrete")


def setup():
    # set passive supports before rails, torch last
    def seq(item):
        (x, y, z), b = item
        if y == -1:
            return 1
        if b == "redstone_torch":
            return 9
        if b.startswith("activator_rail"):
            return 7
        if "rail" in b:
            return 6
        if b.startswith("comparator"):
            return 5
        if "repeater" in b or "wire" in b:
            return 4
        return 3

    for p, b in sorted(layout.items(), key=seq):
        setb(seq((p, b)), *p, b)


def supply(t, amount, carts=2):
    it = ",".join(
        "{Slot:"
        + str(i)
        + 'b,id:"minecraft:sand",count:'
        + str(min(64, amount - 64 * i))
        + "}"
        for i in range((amount + 63) // 64)
    )
    at(t, "data modify block ~ ~2 ~ Items set value [" + it + "]")
    at(
        t,
        "data modify block ~ ~ ~-1 Items set value ["
        + ",".join(
            "{Slot:" + str(i) + 'b,id:"minecraft:hopper_minecart",count:1}'
            for i in range(carts)
        )
        + "]",
    )


def press(t):
    setb(t, -4, 0, -1, button.replace("false", "true"))
    setb(t + 20, -4, 0, -1, button)


def trace(period):
    for name, cmd in [
        ("gate", "~1 ~1 ~ polished_andesite"),
        ("rail", "~ ~ ~ activator_rail[powered=true]"),
        ("det", "~6 ~ ~ detector_rail[powered=true]"),
        ("bulb", "~ ~ ~2 waxed_copper_bulb[lit=true]"),
        ("disp", "~ ~ ~-1 dispenser[triggered=true]"),
    ]:
        at(
            period,
            "execute store success storage smelt:state row."
            + name
            + " int 1 if block "
            + cmd,
        )
    at(
        period,
        "execute store result storage smelt:state row.t int 1 run scoreboard players get #t timer",
    )
    at(period, "data modify storage smelt:state row.cart set value []")
    at(
        period,
        "data modify storage smelt:state row.cart set from entity @e[type=hopper_minecart,limit=1] Items",
    )
    at(period, "data modify storage smelt:state row.pos set value []")
    at(
        period,
        "data modify storage smelt:state row.pos set from entity @e[type=hopper_minecart,limit=1] Pos",
    )
    at(period, "function smelt:info with storage smelt:state row")
    func(
        "info",
        [
            "$say tt=$(t) D=$(disp) G=$(gate) R=$(rail) B=$(bulb) A=$(det) pos=$(pos) cart=$(cart)"
        ],
    )


def run1():
    test(290)
    setup()
    supply(19, 97)
    press(30)
    trace("20..235")
    at(235, "execute as @e[type=hopper_minecart] run function smelt:log")
    tickend(247)


if __name__ == "__main__":
    run1()
