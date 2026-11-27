import gzip
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import lab
from src.ecology import Agent, Config, simulate
from src.economy import scenario
from scripts.garden import garden
from scripts.horizon import assay


class WorldTests(unittest.TestCase):
    def test_fixture_and_replay(self):
        cfg=Config(ticks=20,population=8)
        data=simulate(cfg,7,True)
        self.assertEqual(lab.digest(lab.dump(data)),"097100ec564f489100b6559ec805beb2a942980206a8f3db9b77d7157d5378cb")
        self.assertEqual(data,simulate(cfg,7,True))
        self.assertEqual(data["summary"],simulate(cfg,7)["summary"])

    def test_bounds_lineage_and_release(self):
        for policy in ("rigid","qd","learned","evolvability","novelty","welfare","productivity","diversity","none"):
            cfg=Config(ticks=24,population=8,controller=policy,neural=True,acquired=True)
            d=simulate(cfg,12,True)
            seen=set()
            for uid,parent,birth,g in d["lineage"]:
                self.assertNotIn(uid,seen)
                self.assertTrue(parent is None or parent in seen)
                self.assertTrue(set(g)<={0,1})
                seen.add(uid)
            for r,m,j in zip(d["history"],d["maps"],d["interventions"]):
                self.assertEqual(len(m),r["pop"])
                self.assertLessEqual(r["pop"],2*cfg.population)
                self.assertAlmostEqual(len(set(a[0] for a in m)),r["pop"])
                self.assertGreaterEqual(r["stock"],0)
                self.assertLessEqual(r["stock"],112)
                self.assertLessEqual(r["solutions"],24)
                if r["t"]>=18:
                    self.assertEqual(j[1],"none")

    def test_conservation(self):
        d=simulate(Config(),54)
        stock=64
        for r in d["history"]:
            if r["t"]==32:
                stock*=.25
            stock+=r["input"]-r["harvest"]
            self.assertAlmostEqual(stock,r["stock"],places=9)

    def test_no_damage_controls(self):
        for cfg in (Config(hazard="none"),Config(frequency=0),Config(damage=0)):
            self.assertTrue(all(r["damage"]==0 for r in simulate(cfg,5)["history"]))

    def test_invalid_parameters(self):
        for kw in (dict(frequency=-1),dict(tradeoff=float("nan")),dict(ticks=True),dict(start="bad"),dict(neural=1)):
            with self.assertRaises(ValueError):
                Config(**kw)

    def test_weight_stability(self):
        for neural in (True,False):
            a=Agent(0,(1,1,0,0),0)
            for i in range(300):
                a.learn(i%2,int(i%3==0),Config(capacity=4,neural=neural))
            self.assertTrue(all(-1<=v<=1 for v in a.weights))

    def test_rigid_genome(self):
        cfg=Config(controller="rigid",start="homogeneous",mutation=1.)
        data=simulate(cfg,12,True)
        pre=[g for _,parent,t,g in data["lineage"] if parent is not None and t<=48]
        self.assertTrue(pre)
        self.assertTrue(all(tuple(g)==(0,1,0,1) for g in pre))

    def test_resume_and_integrity(self):
        with tempfile.TemporaryDirectory() as directory,patch.object(lab,"CHECK",Path(directory)):
            lab.run("smoke")
            path=next(Path(directory).rglob("*.gz"))
            original=path.read_bytes()
            lab.run("smoke")
            self.assertEqual(original,path.read_bytes())
            obj=json.loads(gzip.decompress(original))
            obj["run"]["summary"]["survived"]=9
            path.write_bytes(gzip.compress(lab.dump(obj)))
            with self.assertRaises(ValueError):
                lab.run("smoke")


class AssayTests(unittest.TestCase):
    def test_economy(self):
        for flexible in (True,False):
            d=scenario(12,flexible)
            self.assertEqual(d,scenario(12,flexible))
            for r in d["trace"]:
                self.assertTrue(all(v>=0 for v in r["stock"].values()))
                self.assertLessEqual(sum(r["routes"]),8)
            if not flexible:
                self.assertFalse(any(r["routes"][3] or r["routes"][6] for r in d["trace"]))
        with self.assertRaises(ValueError):
            scenario(0,True,12,1)

    def test_common_garden(self):
        a=garden(4,"isolated","short")
        b=garden(4,"isolated","future")
        self.assertEqual(a["updates"],192)
        self.assertEqual(a["parameters"],32)
        self.assertEqual(a["transfer_accuracy"],b["transfer_accuracy"])

    def test_planning(self):
        for depth in (1,6):
            a=assay(2,depth,True)
            self.assertEqual(a,assay(2,depth,True))
            self.assertLessEqual(a["delivered"],48*4)
            self.assertLessEqual(a["reliable_ticks"],48)

