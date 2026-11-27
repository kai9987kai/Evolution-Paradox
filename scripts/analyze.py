"""Rebuild tables, paired inference, plot, and offline replay data from checkpoints."""
import csv
import gzip
import itertools
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lab import CHECK, RESULT, digest, dump, engine_hash, matrix


def interval(delta):
    rng = random.Random(405)
    means = sorted(fmean(rng.choices(delta,k=len(delta))) for _ in range(20000))
    return [means[499],means[19499]]


def table(path, rows):
    with path.open("w",newline="",encoding="utf8") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def main():
    rows, demo, index = [], {}, []
    groups = defaultdict(list)
    budgets=json.loads((ROOT/"configs/budgets.json").read_text())
    for stage in ("smoke","pilot","primary","controls"):
        for cell in matrix(stage):
            for seed in budgets["seeds"][stage]:
                path=CHECK/stage/f"{cell}_{seed}.json.gz"
                raw=path.read_bytes()
                blob=json.loads(gzip.decompress(raw))
                data=blob["run"]
                ident=digest(dump([engine_hash(),stage,cell,seed,data["config"]]))
                if blob["checksum"]!=digest(dump(data)) or blob["identity"]!=ident:
                    raise ValueError(path)
                index.append(dict(path=str(path.relative_to(ROOT)),sha256=digest(raw),bytes=len(raw),seconds=blob["seconds"]))
                row=dict(stage=stage,cell=cell,seed=seed,**data["summary"])
                for metric in ("genotypes","accuracy","memory","early","experienced","harvest","input","welfare","spread","contribution","collective","damage","behavior"):
                    row[metric]=fmean(r[metric] for r in data["history"])
                rows.append(row)
                groups[stage,cell].append(row)
                if stage=="primary" and "maps" in data:
                    demo[cell]=data
    table(RESULT/"worlds.csv",rows)
    table(RESULT/"artifacts.csv",index)
    aggregates=[]
    for (stage,cell),group in groups.items():
        entry=dict(stage=stage,cell=cell,n=len(group))
        for k in list(group[0])[3:]:
            vals=[r[k] for r in group if r[k] is not None]
            entry[k]=fmean(vals) if vals else None
        entry["recovered_count"]=sum(r["recovery"] is not None for r in group)
        aggregates.append(entry)
    table(RESULT/"conditions.csv",aggregates)
    def primary(policy):
        return groups["primary",policy+"-diverse-changing"]
    pairs=[dict(seed=a["seed"],diversity=a["post_pop"],rigid=b["post_pop"],neutral=c["post_pop"],
                delta=a["post_pop"]-b["post_pop"]) for a,b,c in zip(primary("diversity"),primary("rigid"),primary("none"))]
    table(RESULT/"primary_pairs.csv",pairs)
    delta=[r["delta"] for r in pairs]
    effect=fmean(delta)
    prob=sum(abs(fmean(s*d for s,d in zip(sign,delta)))>=abs(effect)-1e-12
             for sign in itertools.product((-1,1),repeat=len(delta)))/2**len(delta)
    ci=interval(delta)
    neutral_ci=interval([r["diversity"]-r["neutral"] for r in pairs])
    stat=dict(n=len(delta),effect=effect,interval=ci,signflip_p=prob,neutral_interval=neutral_ci,
              flag=ci[0]>0 and neutral_ci[0]>0,worlds=len(rows),seconds=sum(r["seconds"] for r in index),bytes=sum(r["bytes"] for r in index))
    (RESULT/"statistics.json").write_bytes(dump(stat))
    economy=json.loads((RESULT/"scenario.json").read_bytes())
    scenario_pairs=[b["delivered"]-a["delivered"] for a,b in zip(economy[::2],economy[1::2])]
    scenario_stats=dict(fixed=fmean(r["delivered"] for r in economy[::2]),adaptive=fmean(r["delivered"] for r in economy[1::2]),
                        delta=fmean(scenario_pairs),ci=interval(scenario_pairs))
    (RESULT/"scenario_stats.json").write_bytes(dump(scenario_stats))
    (ROOT/"dashboard/data.js").write_text("const LAB="+json.dumps(dict(worlds=demo,stats=stat,economy=economy[1],aggregates=aggregates),separators=(",",":"))+";",encoding="utf8")
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="360" viewBox="0 0 720 360"><rect width="720" height="360" fill="#f6f5ee"/><g font-family="sans-serif" fill="#203c39"><text x="32" y="35" font-size="20">Post-shock population difference, diversity minus rigid</text>']
    lo=min(-1,min(delta)); hi=max(1,max(delta))
    def y(v):return 288-(v-lo)/(hi-lo)*218
    svg.append(f'<path d="M48 {y(0)} H692" stroke="#82938b" stroke-dasharray="4 4"/>')
    for i,r in enumerate(pairs):
        x=56+55*i
        svg.append(f'<line x1="{x}" y1="{y(0)}" x2="{x}" y2="{y(r["delta"])}" stroke="#397869" stroke-width="3"/><circle cx="{x}" cy="{y(r["delta"])}" r="5" fill="#14554b"/><text x="{x}" y="316" font-size="11" text-anchor="middle">{r["seed"]}</text><text x="{x}" y="{y(r["delta"])-9}" font-size="11" text-anchor="middle">{r["delta"]:+.1f}</text>')
    (RESULT/"primary.svg").write_text("".join(svg)+'</g></svg>',encoding="utf8")
    print(json.dumps(stat),json.dumps(scenario_stats))


if __name__=="__main__":
    main()

