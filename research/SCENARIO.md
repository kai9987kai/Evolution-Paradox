# The fictional civilisation and the production game

In the brief, preservation protects a finely interlocked production system until a scarce input and a later catastrophe threaten it. We represented this as an authored inventory game. The ecology paper's population endpoint and this game's deliveries answer separate questions.

| Fictional element | Executable assumption | What the experiment measures |
|---|---|---|
| Interdependent producers | Eight shared worker slots per tick, seven candidate routes with per-route capacities, stocks A–E | Allocations, intermediate stocks, completed deliveries |
| Scarce mineral | One unit arrives each tick before tick 12, then external inflow stops | Whether stored inputs can sustain milling |
| Thermal substitute | Two A plus four power yield two C | Whether workers discover and afford a route around the mineral bottleneck |
| External catastrophe | Tick 34 divides each stock by three and reduces power inflow for five ticks | Delivery continuity under a common shock |
| Preservation or flexibility | Fixed teams use five known routes. Flexible teams spend some action slots exploring the catalog | Value of access to discoverable alternatives under this recipe graph |

## Observations

Across eight seed pairs, fixed teams delivered 43.00 final units on average and flexible teams delivered 156.00. The mean gain was 113.00, with a paired 95% bootstrap interval of 112.25–113.75. The 52-tick demand cap was three units per tick. Flexible teams reached that ceiling in all eight runs. In seed 601 they discovered thermal processing at tick 2 and recycling at tick 6. The fixed team delivered 44 units in that seed. Full inventories, route executions, constrained routes and discoveries are in results/scenario.json.

Once mineral is exhausted, the fixed team has no route for replenishing C. Both assembly and finishing consume C. A feasible thermal alternative removes that cut in the dependency graph. The comparison bundles route availability with exploration cost, and the demand ceiling hides any further differences among flexible teams. A route being input-limited in a snapshot does not by itself establish that it limits final throughput.

The fictional story may invite claims about intelligence, survival over centuries, or speculative technologies. The experiment establishes only that these authored supply routes can meet this authored demand. A tick has no mapping to years. Agent choices use a shared greedy work board and random proposals. The catalog supplies the alternatives in advance. A stronger follow-up would vary graph topology, substitution efficiency, deadline and demand jointly, including cases where exploration consumes scarce action slots and no affordable substitute exists.

Run `python lab.py scenario` and `python scripts/analyze.py` to reproduce the comparison. For alternate deadlines, call `src.economy.scenario(seed, flexible, deadline, event, ticks)`.

