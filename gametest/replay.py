import json

from proto import at, func, test, tickend
from rig import press, supply, trace

test(290)
at(3, "place template smelt:copy ~-4 ~-1 ~-1")
supply(22, 97, 1)
press(30)
trace("29..224")
commands = []
fields = []
for x, y, z, block, p in json.load(open("layout.json")):
    for k in ["powered", "lit", "triggered", "extended", "power"]:
        if k not in p or k == "powered" and block == "minecraft:waxed_copper_bulb":
            continue
        i = len(fields)
        fields.append([x, y, z, k])
        key = "i" + str(i)
        if k == "power":
            for step in range(16):
                commands.append(
                    f"execute if block ~{x} ~{y} ~{z} {block}[power={step}] run data modify storage smelt:state extra.{key} set value {step}"
                )
        else:
            commands.append(
                f"execute store success storage smelt:state extra.{key} int 1 if block ~{x} ~{y} ~{z} {block}[{k}=true]"
            )
for z in [0, 1]:
    i = len(fields)
    fields.append([1, 1, z, "stone"])
    key = "i" + str(i)
    commands.append(
        f"execute store success storage smelt:state extra.{key} int 1 if block ~1 ~1 ~{z} polished_andesite"
    )
cmd = "$say changes=" + " ".join("$(i" + str(k) + ")" for k in range(len(fields)))
func("signals", commands + ["function smelt:snap with storage smelt:state extra"])
func("snap", [cmd])
at("29..224", "function smelt:signals")
tickend(244)
json.dump(fields, open("fields.json", "w"))
