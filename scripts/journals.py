"""Materialise append-only, content-checked replay journals and the task manifest."""
import gzip
import json
import sys
from dataclasses import asdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab import ROOT,CHECK,RESULT,Config,dump,digest,matrix


def immutable(path,body):
    if path.exists():
        if path.read_bytes()!=body:
            raise RuntimeError(f"Journal mismatch at {path}")
    else:
        with path.open("xb") as f:
            f.write(body)


def main():
    lines=[]
    births=[]
    for stage in ("smoke","pilot","primary","controls"):
        for path in sorted((CHECK/stage).glob("*.gz")):
            snapshot=json.loads(gzip.decompress(path.read_bytes()))
            d=snapshot["run"]
            if "interventions" not in d:
                continue
            for t,policy,eligible,born in d["interventions"]:
                key=f"{stage}/{path.stem}/{t}"
                lines.append(dump(dict(id=key,checkpoint=snapshot["checksum"],tick=t,policy=policy,
                                       observation=dict(eligible=eligible),prediction=None,
                                       automatic_judgement="birth cap satisfied" if born<=max(1,d["config"]["population"]//6) else "violation",
                                       supervisor_decision=None,rationale="configured automatic reproduction ranking",
                                       intervention=dict(births=born),ai_reviewed=False)))
            for uid,parent,t,g in d["lineage"]:
                births.append(dump(dict(checkpoint=snapshot["checksum"],organism=uid,parent=parent,birth=t,genome=g)))
    for name,rows in (("interventions",lines),("lineages",births)):
        immutable(RESULT/(name+".jsonl.gz"),gzip.compress(b"\n".join(rows)+b"\n",mtime=0))
    manifest=dict(version="eco-1",dataset="procedural cue streams v1",defaults=asdict(Config()),
                  cells={s:matrix(s) for s in ("smoke","pilot","primary","controls")},
                  probes=dict(terminal="balanced temporal equivalence, seed XOR 889911",support=4,late=12),
                  architectures=["four-entry cue table","four-weight reward-gated tanh readout","Sonapse-LAB 4x2 softmax (supplement)"])
    (ROOT/"configs/manifest.json").write_bytes(json.dumps(manifest,indent=2).encode())
    print(len(lines),"automatic tick records;",len(births),"birth/founder records")


if __name__=="__main__":
    main()

