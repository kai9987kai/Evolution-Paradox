"""Run from any directory with Python 3.12. All simulations are local."""
import argparse
import gzip
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from dataclasses import replace
from src.ecology import Config, simulate
from src.economy import scenario

ROOT = Path(__file__).resolve().parent
RESULT = ROOT/"results"
CHECK = ROOT/"checkpoints"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def engine_hash():
    return digest(b"".join((ROOT/f).read_bytes() for f in ("src/ecology.py","src/economy.py","lab.py")))


def dump(obj):
    return json.dumps(obj,separators=(",",":"),allow_nan=False).encode()


def matrix(stage):
    if stage == "pilot":
        return {"neutral":{},"rigid":{"controller":"rigid"},"diversity":{"controller":"diversity"}}
    if stage == "primary":
        return {f"{policy}-{start}-{climate}":dict(controller=policy,start=start,changing=climate=="changing")
                for policy in ("none","rigid","diversity") for start in ("homogeneous","diverse") for climate in ("stable","changing")}
    if stage == "controls":
        cells = {"baseline":{}}
        for key,levels in dict(controller=["productivity","welfare","evolvability","novelty","qd","learned"],
                               tradeoff=[0,1.2],mutation=[.03,.45],volatility=[.02,.4],damage=[.8,2.8],
                               recovery=[.25,.8],adaptation=[.03,.6],capacity=[.5,1.5],start=["mixed"],
                               cooperate=[False],neural=[True],acquired=[True]).items():
            for level in levels:
                cells[f"{key}-{level}"] = {key:level}
        for hazard in ("weather","token"):
            for frequency in (.07,.19,.38):
                for cost in (.02,.35):
                    cells[f"{hazard}-{frequency}-{cost}"] = dict(hazard=hazard,frequency=frequency,immune_cost=cost)
        cells.update(free=dict(hazard="none"),neural_acquired=dict(neural=True,acquired=True),
                     weak=dict(controller="rigid",strength=.35),low_reward=dict(controller="productivity",reward=.35))
        return cells
    return {"smoke":dict(ticks=20,population=8)}


def run(stage, custom=None):
    settings = json.loads((ROOT/"configs/budgets.json").read_text())
    cells = matrix(stage) if custom is None else {"custom":json.loads(Path(custom).read_text())}
    folder = CHECK/stage
    folder.mkdir(parents=True,exist_ok=True)
    started = time.perf_counter()
    count = reused = 0
    for name, overrides in cells.items():
        cfg = replace(Config(),**overrides)
        for seed in settings["seeds"][stage]:
            path = folder/f"{name}_{seed}.json.gz"
            ident = digest(dump([engine_hash(),stage,name,seed,vars(cfg)]))
            if path.exists():
                saved = json.loads(gzip.decompress(path.read_bytes()))
                if saved["identity"] != ident or digest(dump(saved["run"])) != saved["checksum"]:
                    raise ValueError(f"Incompatible checkpoint {path}. Choose a fresh output directory/version.")
                reused += 1
                continue
            if time.perf_counter()-started>settings["stage_seconds"]:
                raise TimeoutError("Stage budget reached. Resume the same command.")
            begin = time.perf_counter()
            data = simulate(cfg,seed,detail=seed==settings["seeds"][stage][0])
            elapsed = time.perf_counter()-begin
            if elapsed>settings["world_seconds"]:
                raise TimeoutError("World time exceeded")
            payload = gzip.compress(dump(dict(identity=ident,checksum=digest(dump(data)),seconds=elapsed,run=data)),mtime=0)
            if len(payload)>settings["world_bytes"]:
                raise ValueError("World storage budget exceeded")
            temp = path.with_name(path.name+f".{os.getpid()}.tmp")
            temp.write_bytes(payload)
            try:
                os.link(temp,path)
            finally:
                temp.unlink()
            count += 1
    print(json.dumps(dict(stage=stage,created=count,reused=reused,seconds=time.perf_counter()-started)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(__doc__)
    p.add_argument("stage",choices=("smoke","pilot","primary","controls","scenario","custom"))
    p.add_argument("--config",help="JSON object overriding default world parameters for custom stage")
    args=p.parse_args()
    if args.stage=="scenario":
        RESULT.mkdir(exist_ok=True)
        data=[scenario(s,mode) for s in range(601,609) for mode in (False,True)]
        (RESULT/"scenario.json").write_bytes(dump(data))
        print("Wrote 16 scenario runs")
    elif (args.stage=="custom") != bool(args.config):
        p.error("custom requires --config")
    else:
        run(args.stage,args.config)

