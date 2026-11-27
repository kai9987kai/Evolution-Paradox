"""Verify the freeze, run integrity, paired summaries, release inventory and PDF."""
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import json
import sys
from statistics import fmean
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from lab import CHECK,RESULT,dump,digest


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--record",action="store_true",help="Create the initial content inventory")
    args=p.parse_args()
    for r in json.loads((ROOT/"research/freeze.json").read_text(encoding="utf-8-sig")):
        matches=list(ROOT.rglob(r["File"]))
        if len(matches)!=1 or digest(matches[0].read_bytes()).upper()!=r["Hash"]:
            raise ValueError(f"Frozen file mismatch: {r['File']}")
    for file in CHECK.rglob("*.json.gz"):
        blob=json.loads(gzip.decompress(file.read_bytes()))
        if digest(dump(blob["run"]))!=blob["checksum"]:
            raise ValueError(file)
    with (RESULT/"primary_pairs.csv").open() as f:
        delta=[float(r["delta"]) for r in csv.DictReader(f)]
    stats=json.loads((RESULT/"statistics.json").read_bytes())
    if len(delta)!=12 or fmean(delta)!=stats["effect"]:
        raise ValueError("Primary summary mismatch")
    inventory=ROOT/"research/SHA256SUMS.json"
    if args.record:
        paths=[p for d in ("checkpoints","configs","dashboard","results","research","scripts","src","tests","vendor")
               for p in (ROOT/d).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p!=inventory]
        paths.extend(ROOT/f for f in ("lab.py","README.md","requirements.txt",".gitattributes",".gitignore"))
        entries={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in sorted(paths)}
        with inventory.open("x",encoding="utf8") as out:
            json.dump(entries,out,indent=2)
    entries=json.loads(inventory.read_bytes())
    for name,expected in entries.items():
        if digest((ROOT/name).read_bytes())!=expected:
            raise ValueError(f"Inventory mismatch: {name}")
    print(f"Verified {len(entries)} files, freeze and primary summary.")


if __name__=="__main__":
    main()

