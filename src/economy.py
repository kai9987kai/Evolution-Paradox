"""Inventory-conserving production game, on a separate clock from the ecology."""
from random import Random

# name, input stocks, output, output yield, worker capacity per tick
ROUTES = [
    ("grow", {"power":1}, "A", 3, 2),
    ("carry", {"A":1,"power":1}, "B", 2, 3),
    ("mill", {"B":1,"mineral":1}, "C", 3, 2),
    ("thermal", {"A":2,"power":4}, "C", 2, 2),
    ("assemble", {"B":1,"C":1}, "D", 2, 3),
    ("finish", {"D":1,"C":1}, "E", 2, 3),
    ("recycle", {"waste":2,"power":1}, "B", 1, 1),
]


def scenario(seed: int, flexible: bool, deadline: int=12, event: int=34, ticks: int=52):
    if not 0 < deadline < event < ticks <= 256:
        raise ValueError("Expected ordered deadlines within horizon")
    rng = Random(seed)
    stock = dict.fromkeys(("A","B","C","D","E","mineral","power","waste"),0)
    known = {0,1,2,4,5}
    trace = []
    delivered = 0
    for t in range(ticks):
        if t == event:
            for k in stock:
                stock[k] //= 3
        stock["power"] = min(22,stock["power"]+(5 if event<=t<event+5 else 11))
        stock["mineral"] += int(t<deadline)
        used = [0]*len(ROUTES)
        discovery = []
        # Shared work board. Each assignment consumes one of eight action slots.
        for _ in range(8):
            proposal = rng.randrange(len(ROUTES))
            explore = rng.random()<.18
            def feasible(i):
                _,need,_,_,cap = ROUTES[i]
                return used[i]<cap and all(stock[k]>=v for k,v in need.items())
            if flexible and explore and proposal not in known:
                if feasible(proposal):
                    known.add(proposal)
                    discovery.append(ROUTES[proposal][0])
                continue
            options = [i for i in sorted(known) if feasible(i)]
            if not options:
                break
            # Prioritise downstream demand while reserving intermediate stocks.
            i = max(options,key=lambda i: ({"A":3,"B":4,"C":5,"D":6,"E":8}[ROUTES[i][2]]
                                           -stock[ROUTES[i][2]] + .02*rng.random()))
            _,need,out,qty,_ = ROUTES[i]
            for k,v in need.items():
                stock[k] -= v
            stock[out] += qty
            used[i] += 1
        sale = min(3,stock["E"])
        stock["E"] -= sale
        stock["waste"] += sale
        delivered += sale
        blocked = [name for i,(name,need,_,_,_) in enumerate(ROUTES) if i in known and any(stock[k]<v for k,v in need.items())]
        trace.append(dict(t=t,stock=stock.copy(),delivered=sale,routes=used,blocked=blocked,discovery=discovery))
    return dict(seed=seed,flexible=flexible,deadline=deadline,event=event,delivered=delivered,trace=trace)

