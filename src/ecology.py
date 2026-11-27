"""Finite digital ecology. All randomness belongs to a world or its task stream."""
from __future__ import annotations

from copy import deepcopy
from collections import Counter
from dataclasses import asdict, dataclass, field, replace
from math import tanh, isfinite
from random import Random
from statistics import fmean, pstdev

VERSION = "eco-1"
CELLS = 8


@dataclass(frozen=True)
class Config:
    ticks: int = 64
    population: int = 20
    controller: str = "none"
    start: str = "diverse"
    hazard: str = "token"
    frequency: float = .19
    damage: float = 1.6
    recovery: float = .48
    adaptation: float = .15
    immune_cost: float = .12
    tradeoff: float = .32
    mutation: float = .18
    volatility: float = .12
    changing: bool = True
    acquired: bool = False
    neural: bool = False
    cooperate: bool = True
    strength: float = 1.
    reward: float = 1.
    capacity: float = 1.

    def __post_init__(self):
        assert_config = (self.controller in ("none","productivity","rigid","diversity","welfare","evolvability","novelty","qd","learned")
                         and self.start in ("homogeneous","mixed","diverse")
                         and self.hazard in ("none","token","weather"))
        if not assert_config or type(self.population) is not int or not 4 <= self.population <= 64 or type(self.ticks) is not int or not 16 <= self.ticks <= 256:
            raise ValueError("Invalid categories or world size")
        for key in ("frequency","recovery","adaptation","mutation","volatility","strength"):
            if not 0 <= getattr(self,key) <= 1:
                raise ValueError(key)
        for key in ("damage","immune_cost","tradeoff","reward","capacity"):
            if not isfinite(getattr(self,key)) or not 0 <= getattr(self,key) <= 4:
                raise ValueError(key)
        for key in ("changing","acquired","neural","cooperate"):
            if type(getattr(self,key)) is not bool:
                raise ValueError(key)


@dataclass
class Agent:
    id: int
    g: tuple[int,...]  # innate bit bias, cue-memory use, defence, sharing
    pos: int
    energy: float = 7.
    weights: list[float] = field(default_factory=lambda:[0.]*4)
    cue: int = 0
    status: int = 0
    key: int = -1
    hits: int = 0
    trials: int = 0
    action: int = 0

    def score(self, cue: int, neural: bool) -> tuple[int,float]:
        slot = 2*cue + self.cue*self.g[1]
        if neural:
            features = (1.,2*cue-1.,2*self.cue*self.g[1]-1.,1. if cue == self.cue*self.g[1] else -1.)
            value = tanh(sum(w*x for w,x in zip(self.weights,features)))
        else:
            value = self.weights[slot]
        return slot, value + (.16 if cue ^ self.g[0] else -.16)

    def learn(self, cue: int, target: int, cfg: Config):
        slot, score = self.score(cue,cfg.neural)
        self.action = int(score >= 0)
        good = self.action == target
        error = (2*target-1) - max(-1.,min(1.,score))
        rate = .22*cfg.capacity
        if cfg.neural:
            # Three-factor inspired update: eligibility, signed error, gain.
            features = (1.,2*cue-1.,2*self.cue*self.g[1]-1.,1. if cue == self.cue*self.g[1] else -1.)
            gain = min(2., .7*abs(error)+.3*int(not good))
            for j,x in enumerate(features):
                self.weights[j] = max(-1.,min(1.,self.weights[j]+rate*.25*gain*error*x))
        else:
            self.weights[slot] = max(-1.,min(1.,self.weights[slot]+rate*error))
        self.cue = cue
        self.trials += 1
        self.hits += good
        return good


def average(values):
    return fmean(values) if values else 0.


def simulate(cfg: Config, seed: int, detail: bool = False) -> dict:
    rng, climate = Random(seed), Random(seed ^ 708193)
    agents = []
    founder = (0,1,0,1)
    for i in range(cfg.population):
        varied = tuple(rng.randrange(2) for _ in founder)
        use = cfg.start == "diverse" or (cfg.start == "mixed" and i%2)
        agents.append(Agent(i,varied if use else founder,i%CELLS))
    uid = len(agents)
    lineage = [[a.id,None,0,list(a.g)] for a in agents]
    stocks = [8.]*CELLS
    history, maps, interventions = [], [], []
    solutions, behavior_counts = set(), Counter()
    payoff, visits = [0.,0.], [0,0]
    last_arm, last_value = None, 0.
    season = token = 0
    shock, release = cfg.ticks//2, cfg.ticks*3//4
    for t in range(cfg.ticks):
        flip, roll = climate.random(),climate.random()
        if roll < cfg.adaptation:
            token ^= 1
        if cfg.changing and t >= shock and (t == shock or flip < cfg.volatility):
            season ^= 1
        cues = [climate.randrange(2) for _ in stocks]
        events = [climate.random()<cfg.frequency for _ in stocks]
        if t == shock:
            stocks = [x*.25 for x in stocks]
            # Common loss challenge, independent of controller score
            agents = [a for a in sorted(agents,key=lambda a:a.id) if a.id%5]
        added = 0.
        for p in range(CELLS):
            supply = 3.2 if (p%2 == season) else 2.4
            if shock <= t < shock+5:
                supply *= .45
            added += min(supply,14.-stocks[p])
            stocks[p] = min(14.,stocks[p]+supply)
        rng.shuffle(agents)
        correct, memory_hits, young_hits, old_hits, harvest = [], [], [], [], 0.
        costs, moved, contributions = 0., 0, 0.
        local = {}
        desc = {}
        for a in agents:
            step = (1 if a.action else -1)
            neighbor = (a.pos+step)%CELLS
            if stocks[neighbor] > stocks[a.pos]+.25:
                a.pos = neighbor
                moved += 1
                a.energy -= .14
            p = a.pos
            previous = a.cue
            target = cues[p] ^ season ^ (previous if p%3==2 else 0)
            ok = a.learn(cues[p],target,cfg)
            correct.append(ok)
            if p%3==2:
                memory_hits.append(ok)
            (young_hits if a.trials<=4 else old_hits).append(ok)
            take = min(stocks[p], .45 + 1.65*ok)
            stocks[p] -= take
            harvest += take
            a.energy += take
            if events[p] and cfg.hazard != "none":
                a.status = 1
            if a.status:
                protected = cfg.hazard == "token" and a.g[2] and a.key == token
                loss = cfg.damage*(.35 if protected else 1.)
                if cfg.hazard == "token" and a.g[2]:
                    a.key = token
                a.energy -= loss
                costs += loss
                if rng.random()<cfg.recovery:
                    a.status = 0
            a.energy -= .83 + cfg.tradeoff*(.17*cfg.capacity+.18*a.g[1]) + cfg.immune_cost*a.g[2]
            local.setdefault(p,[]).append(a)
            desc[a.id] = (a.pos%3, previous,a.action)
            if ok and take>=1:
                solutions.add((p%3,season,cues[p],previous,a.action))
        if cfg.cooperate:
            for group in local.values():
                poor = min(group,key=lambda a:a.energy)
                for a in group:
                    if a.g[3] and a.energy > poor.energy+1:
                        share = min(.45,(a.energy-poor.energy)/2)
                        a.energy -= share
                        poor.energy += share
                        contributions += share
        agents = [a for a in agents if a.energy>0]
        counts = Counter(a.g for a in agents)
        active = cfg.controller if t < release else "none"
        value = len(agents)/cfg.population + average(correct)*cfg.reward
        if active == "learned":
            if last_arm is not None:
                visits[last_arm] += 1
                payoff[last_arm] += (value-last_value-payoff[last_arm])/visits[last_arm]
            arm = rng.randrange(2) if rng.random()<.2 else int(payoff[1]>payoff[0])
            active = ("productivity","diversity")[arm]
            last_arm,last_value = arm,value
        eligible = [a for a in agents if a.energy >= 9.]
        elite = {}
        for a in eligible:
            d = desc[a.id]
            if d not in elite or elite[d].energy<a.energy:
                elite[d] = a
        def priority(a: Agent) -> float:
            skill = a.hits/max(1,a.trials)
            rarity = 1/counts[a.g]
            objectives = {"productivity":skill*cfg.reward,"rigid":sum(x==y for x,y in zip(a.g,founder))/4,
                          "diversity":rarity,"welfare":min(a.energy/14,1)*.5+.5*a.g[3],
                          "evolvability":.5*rarity+.5*a.g[1],"novelty":1/(1+behavior_counts[desc[a.id]]),
                          "qd":float(elite[desc[a.id]] is a),"none":0.}
            return cfg.strength*objectives[active]+rng.random()*.30
        eligible.sort(key=priority,reverse=True)
        births = 0
        for a in eligible[:max(0, cfg.population*2-len(agents))][:max(1,cfg.population//6)]:
            child_g = tuple(x ^ int(rng.random()<cfg.mutation and not (active=="rigid" and rng.random()<cfg.strength)) for x in a.g)
            a.energy -= 4.6
            child = Agent(uid,child_g,a.pos,4.,a.weights.copy() if cfg.acquired else [0.]*4)
            agents.append(child)
            lineage.append([uid,a.id,t+1,list(child_g)])
            births += 1
            uid += 1
        behavior_counts.update(desc.values())
        energies = [a.energy for a in agents]
        row = dict(t=t,pop=len(agents),genotypes=len(set(a.g for a in agents)),solutions=len(solutions),
                   accuracy=average(correct),memory=average(memory_hits),early=average(young_hits),experienced=average(old_hits),
                   harvest=harvest,input=added,damage=costs,effort=len(correct)+moved,
                   welfare=average(energies),spread=pstdev(energies) if energies else 0,
                   contribution=contributions,collective=int(len(agents)>=cfg.population and average(correct)>=.7),
                   births=births,stock=sum(stocks),behavior=len(behavior_counts))
        history.append(row)
        if detail:
            maps.append([[a.id,a.pos,*a.g] for a in agents])
            interventions.append([t,active,len(eligible),births])
    before = average([r["pop"] for r in history[shock-4:shock]])
    recovered = next((r["t"]-shock for r in history[shock:] if before and r["pop"]>=before),None)
    post = history[shock:]
    summary = dict(post_pop=average([r["pop"] for r in post]),end_pop=len(agents),survived=int(bool(agents)),
                   recovery=recovered,solutions=len(solutions),transfer=history[shock]["accuracy"],
                   released=average([r["accuracy"] for r in history[release:]]),
                   efficiency=sum(r["harvest"] for r in history)/max(1,sum(r["effort"] for r in history)))
    # Terminal clones solve a withheld, balanced temporal rule. No feedback returns to ecology.
    probe_rng = Random(seed ^ 889911)
    order = [(c,m) for c in (0,1) for m in (0,1)]*4
    probe_rng.shuffle(order)
    first, later, delays = [], [], []
    for survivor in agents:
        clone = deepcopy(survivor)
        streak = 0
        latency = len(order)+1
        for k,(cue,previous) in enumerate(order):
            clone.cue = previous
            success = clone.learn(cue,int(cue == previous),cfg)
            (first if k<4 else later).append(success)
            streak = streak+1 if success else 0
            if streak>=3:
                latency = min(latency,k+1)
        delays.append(latency)
    summary.update(probe_initial=average(first),probe_late=average(later),probe_latency=average(delays) if delays else None,
                   probe_subjects=len(agents))
    result = dict(version=VERSION,seed=seed,config=asdict(cfg),history=history,summary=summary)
    if detail:
        result.update(lineage=lineage,maps=maps,interventions=interventions)
    return result

