"""Matched-observation resource-allocation assay, independent of primary worlds."""
from functools import lru_cache
from random import Random
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.analyze import ROOT, table


@lru_cache(maxsize=40000)
def decision(reserve: int, buffer: int, lean: bool, depth: int, multi: bool):
    """Bounded forward search with a fixed public transition prior."""
    actions=[]
    for invest in range(min(2,reserve)+1):
        yield_now=min(4,reserve-invest)
        protected=min(5,buffer+invest)
        delivered=min(4,yield_now+min(protected,4-yield_now))
        remaining=protected-(delivered-yield_now)
        score=delivered+(1.0 if multi and delivered>=3 else 0.)+.10*remaining*multi
        if depth>1:
            for future,p in ((lean,.75),(not lean,.25)):
                nxt=min(8,reserve-invest-yield_now+(1 if future else 6))
                score+=.9*p*decision(nxt,remaining,future,depth-1,multi)[0]
        actions.append((score,invest,delivered,remaining,yield_now))
    return max(actions,key=lambda a:a[0])


def assay(seed,depth,multi):
    rng=Random(seed)
    reserve,buffer,lean=6,1,False
    delivered=reliable=0
    for t in range(48):
        _,invest,served,buffer,used=decision(reserve,buffer,lean,depth,multi)
        delivered+=served
        reliable+=served>=3
        if rng.random()<.25:
            lean=not lean
        # Excess arriving stock can spoil; storage is the bounded alternative.
        reserve=min(8,reserve-invest-used+(1 if lean else 6))
    return dict(seed=seed,horizon=depth,multi=multi,delivered=delivered,reliable_ticks=reliable)


if __name__=="__main__":
    rows=[assay(s,h,m) for s in range(4101,4109) for h in (1,6) for m in (False,True)]
    table(ROOT/"results/horizon.csv",rows)
    print("32 allocation runs",decision.cache_info())

