from proto import at, test, tickend
from rig import press, supply, trace

# Only the external pulse timing changes. The same shulker supplies every cart.
test(910)
at(3, "place template smelt:copy ~-4 ~-1 ~-1")
supply(18, 384, 4)
for a in [30, 228, 428, 629]:
    press(a)
    at(a, "say PULSE")
    at(a + 192, "kill @e[type=hopper_minecart]")
    at(a + 193, "kill @e[type=item]")
trace("24..820")
tickend(833)
