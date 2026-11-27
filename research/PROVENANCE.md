# Provenance and model cards

On 27 November 2026, the public GitHub API was used to enumerate the owner's repositories and inspect the two relevant default-branch trees, commit IDs, license information, release listings, code and test inventories. Neither latest-release listing returned a release. The tree of Sonapse-LAB contained artifacts/tidal_core.pt (1,330,983 bytes) and vendored connectome data. The sonapse-evo tree query returned no weight artifact matching pt, pth, npz or safetensors. Inventory is limited to those public locations and extensions.

| Source and revision | What was inspected | Use |
|---|---|---|
| [Sonapse-LAB at 363681de](https://github.com/kai9987kai/Sonapse-LAB/tree/363681de1942d3fd86bfe1d6bc4d35144b8a3a83) | LICENSE including third-party notices, synapse/agent.py, learning.py, neuromodulation.py, eprop.py, test inventory (336 matching Python test filenames including vendor code) | Only learning.py and the root LICENSE were copied byte-for-byte. The common garden executes its fresh_weights, predict and fit_readout functions. |
| [sonapse-evo at eb498fba](https://github.com/kai9987kai/sonapse-evo/tree/eb498fba40564df88d777dd4aa3c5abe09252590) | Apache-2.0 metadata, substrate/plasticity.py and tests/test_plasticity.py, 22 matching Python test filenames | Conceptual reference for surprise and reward gating. The four-weight policy is independently implemented. |

The GitHub license detector classified Sonapse-LAB's combined LICENSE as NOASSERTION. The actual document contains Apache 2.0 and additional vendored notices. The copy in vendor/sonapse/LICENSE retains the full text. learning.py SHA-256 is 72b4d9508e65345e02f0cb7e7aa909ea2ff67ddeb1ce91d9c497f2cc78bae14. No source repository or trained model was modified. No source project test suite was executed here and no percentage coverage of upstream projects is asserted. The third-party tests inspected include gain clipping and sign constraints. Local statement coverage is recorded separately in coverage.txt.

## Architecture cards

- **Table ecology policy.** Four learned entries, two possible actions, immediate automatic correctness feedback, locus-controlled memory and innate cue bias. Intended for reproducible finite-world comparisons.
- **Gated ecology readout.** Four scalars, tanh activation and bounded signed-error updates. Same cues, feedback and per-live-tick label budget. The mechanism abstracts upstream gating. It has no connectome, donor modules, imported weights or structural growth.
- **Sonapse common-garden readout.** Unchanged upstream NumPy module with gradient, direct, ridge and lesion interfaces intact. The experiment uses one gradient update per labeled decision, four features, two outputs and zero-initialized weights. A group has four heads. Tests exercise the used interface, without certifying every upstream method.
- **Population controllers.** Controllers rank energy-eligible parents and share reproduction limits. Productivity ranks lifetime accuracy, diversity ranks inverse frequency, rigid ranks founder similarity and suppresses mutation, welfare combines energy and sharing, evolvability combines memory and rarity. The novelty policy ranks rare behavioral bins. The quality-diversity policy admits a per-bin energy elite to priority selection. The learned arm adapts a two-action bandit from population and accuracy changes. Welfare and evolvability objectives are assumptions encoded by the researcher.
- **Allocation and production models.** A small expected-value planner solves a bounded reserve and buffer task. A separate team schedules authored production routes. The latter has no neural inputs or learned reward.
- **Task generator.** Procedural binary cue streams and independent environment seeds. No private or external training examples, human labels or teacher calls. Four binary loci yield at most 16 genotypes. The primary test seeds were reserved before analysis and are public for replay.

## Scientific references

Primary literature links and version identifiers appear in PAPER.md. The fictional premise came only from the user's brief. The project does not use story text or an external dataset.

