"""Exploratory realized-load control. Calibrate on development worlds only."""
import gzip
import json
import sys
from pathlib import Path
from statistics import fmean

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lab import CHECK,RESULT,Config,simulate,digest,dump
from scripts.analyze import table,interval
from scripts.journals import immutable


def trial(seed,kind,damage):
    data=simulate(Config(hazard=kind,damage=damage),seed,True)
    # Snapshots show the living population after each tick. At shock, the
    # deterministic member-loss rule precedes the next decision opportunity.
    starting=list(range(data["config"]["population"]))
    trials=0
    for r,occupants in zip(data["history"],data["maps"]):
        if r["t"]==len(data["history"])//2:
            starting=[uid for uid in starting if uid%5]
        trials+=len(starting)
        starting=[a[0] for a in occupants]
    loss=sum(r["damage"] for r in data["history"])
    return data,loss/trials


def main():
    rows=[]
    for kind,scales in (("token",[1.6]),("weather",[.6,.8,1.,1.2,1.4,1.6])):
        for scale in scales:
            for seed in range(5101,5107):
                d,rate=trial(seed,kind,scale)
                rows.append(dict(seed=seed,hazard=kind,damage=scale,loss_per_trial=rate,post_pop=d["summary"]["post_pop"]))
    target=fmean(r["loss_per_trial"] for r in rows if r["hazard"]=="token")
    choices={d:fmean(r["loss_per_trial"] for r in rows if r["damage"]==d and r["hazard"]=="weather")
             for d in (.6,.8,1.,1.2,1.4,1.6)}
    chosen=min(choices,key=lambda d:abs(choices[d]-target))
    table(RESULT/"dose_calibration.csv",rows)
    test=[]
    folder=CHECK/"matched"
    folder.mkdir(exist_ok=True)
    for seed in range(5201,5209):
        for kind,scale in (("token",1.6),("weather",chosen)):
            d,rate=trial(seed,kind,scale)
            immutable(folder/f"{kind}_{seed}.json.gz",gzip.compress(dump(dict(checksum=digest(dump(d)),run=d)),mtime=0))
            test.append(dict(seed=seed,hazard=kind,damage=scale,loss_per_trial=rate,post_pop=d["summary"]["post_pop"]))
    table(RESULT/"dose_test.csv",test)
    diffs=[a["post_pop"]-b["post_pop"] for a,b in zip(test[::2],test[1::2])]
    result=dict(calibration_target=target,chosen=chosen,token_loss=fmean(r["loss_per_trial"] for r in test[::2]),
                weather_loss=fmean(r["loss_per_trial"] for r in test[1::2]),token_minus_weather=fmean(diffs),ci=interval(diffs))
    (RESULT/"dose_stats.json").write_bytes(dump(result))
    print(json.dumps(result))


if __name__=="__main__":
    main()

