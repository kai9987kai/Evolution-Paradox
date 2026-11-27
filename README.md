# Evolution Paradox

A local artificial-life laboratory for testing whether conserving existing forms changes a simulated population's ability to survive a shock. Start with the [research paper](research/PAPER.md), [interactive world replay](dashboard/index.html), or [fictional scenario comparison](research/SCENARIO.md).

In the preregistered comparison, diversity preservation averaged 8.40 living organisms after shock and rigid preservation averaged 8.61. The twelve-seed paired interval for the difference was −1.07 to +0.80 organisms. The production game produced a separate result: discoverable supply routes let teams reach the service ceiling. Every displayed curve is derived from an executed simulation.

## Run and reproduce

Python 3.12.10 on Windows was used. The core ecology, statistics, production, planning and dashboard require only the Python standard library and a browser. For the NumPy common garden, tests, coverage and optional PDF exporter, install the pinned packages in requirements.txt into a separate environment. Run from this directory.

```powershell
python lab.py smoke
python lab.py pilot
python lab.py primary
python lab.py controls
python lab.py scenario
python scripts/matched.py
python scripts/garden.py
python scripts/horizon.py
python scripts/analyze.py
python scripts/journals.py
python -m unittest discover -s tests -v
python -m coverage run --source=src,lab,scripts.garden,scripts.horizon -m unittest discover -s tests
python -m coverage report
python scripts/export_pdf.py
Start-Process dashboard/index.html
```

The dashboard works directly from disk. Change the condition or tick, expand the lineage tree or inspect the separate economy timeline. To serve it over local HTTP, run `python -m http.server 8080 --bind 127.0.0.1` and open /dashboard/ on localhost:8080. The PDF exporter typesets the Markdown and paired measurements locally with ReportLab.

To verify the delivered snapshot before regenerating outputs, run `python scripts/verify.py`. The content inventory includes the PDF and measured runtime records; fresh outputs may differ in metadata and timing.

**Resume** by repeating the same stage command, for example `python lab.py primary`. The runner validates code/config identity and content digest before skipping each finished world. Each file is atomically installed by hard link on this filesystem. Interrupting a world requires recomputing that world, bounded here to 64 ticks for research runs. A content mismatch stops the runner. Preserve a suspect file outside its stage directory and rerun that stage to regenerate and compare. For fresh timing or modified code use a separate copy of the project with an empty checkpoints directory. Derived reports are replaceable. The program keeps raw journals and checkpoints immutable.

**Custom trial** uses a JSON object of Config overrides. Run `python lab.py custom --config configs/example.json`. The fixed custom checkpoint namespace supports one configuration per project copy. The run matrix, all defaults, architecture identifiers, budget and seeds are in configs/. The frozen source digests are in research/freeze.json.

## Architecture

```mermaid
flowchart LR
  S[World seed] --> E[Climate, cues, resource stocks]
  E --> A[Movement, prediction, feedback]
  A --> P[Energy, status and sharing]
  P --> C[Population controller]
  C --> B[Birth, mutation and inheritance]
  B --> A
  A --> Q[Terminal clone probe]
  P --> J[Immutable world checkpoints]
  Q --> J
  J --> T[Paired statistics and world replay]
  R[Independent recipe game] --> D[Scenario report and stock replay]
```

## Data and audit trail

| File or directory | Contents |
|---|---|
| src/ecology.py and lab.py | World state, validated configuration, policies, experiment schedules, resumable runner |
| src/economy.py | Adjustable deadlines, inventory, capacities, shortages and route discovery |
| checkpoints/{smoke,pilot,primary,controls} | Gzipped JSON with the config, seed, tick-level history, summary and SHA-256; first seed of each condition additionally stores every lineage event and population map |
| results/worlds.csv and conditions.csv | All world endpoints and per-cell means with recovery counts |
| results/primary_pairs.csv, primary.svg and statistics.json | Preregistered inference, all twelve pairs, figure and candidate flag |
| results/scenario.json, garden.csv and horizon.csv | Raw supplementary outcomes |
| results/interventions.jsonl.gz and lineages.jsonl.gz | Automatic actions and lineage journals for detailed replay worlds. Supervisor fields are empty because no teacher participated. |
| research/ | Protocol, freeze, resource costs, provenance/model cards, paper, limitations and execution ledger |
| vendor/sonapse/ | Unchanged licensed upstream linear readout and original license |
| dashboard/ | Offline HTML/JS and analysis-generated replay data |

## Scope

The environment uses finite bit traits, synthetic tasks and token hazards. The paper identifies which comparisons are preliminary, what remained untested, and the fresh-seed experiment that would disentangle mutation suppression from parent selection. The simulation measures no real-world pathogen, treatment, human trait or population policy.


