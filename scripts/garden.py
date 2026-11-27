"""Supplementary isolated vs collaborative common garden using an upstream readout.

Each member sees one labelled sample per tick across every policy. Predictions
and group decisions precede feedback. Sixteen feature-task/role combinations.
"""
import itertools
import random
import sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from vendor.sonapse.learning import fresh_weights, fit_readout, predict
from scripts.analyze import table


def garden(seed: int, group: str, policy: str):
    env=random.Random(seed)
    diverse=group=="modular"
    weights=[fresh_weights(4) for _ in range(4)]
    features=[env.randrange(2) for _ in range(4)]
    scores=[[.5]*4 for _ in weights]
    counts=[[0]*4 for _ in weights]
    opportunities=[0]*4
    successes=after=0
    # Matching workers to roles is unnecessary when workers act in isolation.
    for t in range(48):
        prior=features.copy()
        features=[env.randrange(2) for _ in features]
        truths=[features[r] ^ (prior[r] if r%2 else 0) ^ int(t>=24) for r in range(4)]
        if policy=="short":
            assignment=max(itertools.permutations(range(4)),key=lambda a:sum(scores[w][r] for w,r in enumerate(a)))
        else:
            # One-step reward plus a discounted optimistic future value for untested roles.
            assignment=max(itertools.permutations(range(4)),key=lambda a:sum(scores[w][r]+.65/(1+counts[w][r])**.5 for w,r in enumerate(a)))
        if group=="isolated":
            assignment=(0,1,2,3)
        correct=[]
        for w,r in enumerate(assignment):
            specialist=w if diverse else 0
            memory=prior[r] if specialist%2 else 0
            x=np.array([[1.,features[r],memory,features[r]^memory]])
            guess=int(predict(x,weights[w])[0])
            hit=guess==truths[r]
            correct.append(hit)
            weights[w]=fit_readout(x,[truths[r]],weights[w],steps=1,rate=.6)
            counts[w][r]+=1
            scores[w][r]+=.25*(hit-scores[w][r])
            opportunities[w]+=1
        successes+=all(correct)
        after+=int(t>=24)*sum(correct)
    return dict(seed=seed,group=group,policy=policy,collective=successes/48,transfer_accuracy=after/96,
                updates=sum(opportunities),parameters=sum(w.size for w in weights))


if __name__=="__main__":
    rows=[garden(s,g,p) for s in range(3101,3109) for g in ("isolated","homogeneous","modular") for p in ("short","future")]
    table(ROOT/"results/garden.csv",rows)
    print("48 garden runs; 192 member updates per run.")

