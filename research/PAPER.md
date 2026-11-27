# Does preserving existing forms reduce resilience in a finite digital ecology?

**Local research report · 27 November 2026 · Preliminary simulation study**

## Abstract

Twelve independent simulated environments compared diversity-oriented and rigid preservation under the same external disturbances. Mean population over the 32 ticks after a common shock was 8.40 under diversity preservation and 8.61 under rigid preservation. The paired difference was −0.22 organisms (95% bootstrap interval −1.07 to +0.80). The experiment leaves the direction unresolved. Unrestricted worlds averaged 9.55. In a separate production game, access to discoverable alternative routes increased mean deliveries from 43 to 156 units. The first result concerns selection among digital agents. The second follows from the topology and capacities of a designed inventory network. Neither measures human evolution.

## Background and hypotheses

Lenski and colleagues traced the origin of complex computational traits in evolving digital organisms. Their experimental system demonstrated the importance of intermediate functions in that task landscape. Ostrowski and colleagues subsequently examined how specialization and genomic integration affected maintenance of functions. These experiments motivate measuring environment-dependent retention and loss. They provide no basis for a general benefit of disease. [Lenski et al., Nature (2003), DOI 10.1038/nature01568](https://pubmed.ncbi.nlm.nih.gov/12736677/) · [Ostrowski et al. (2007)](https://pubmed.ncbi.nlm.nih.gov/17206577/)

Mouret and Clune introduced MAP-Elites to preserve high-performing solutions across user-defined descriptor bins. Our quality-diversity control selects elites in the current pool of eligible parents. The descriptor choice and the time over which elites survive can both affect results. [Mouret and Clune (2015), arXiv:1504.04909](https://arxiv.org/abs/1504.04909)

The fictional Preservation Paradox suggested a directional hypothesis that rigid preservation reduces post-shock population relative to diversity preservation. The frozen protocol specifies this single primary comparison. Secondary questions concerned hazard load, recognition cost, trait diversity, inheritance of learned weights, collective performance and dependence on the controller.

## Ecology, architectures and data

The dataset consists of seeded eight-patch ring worlds. Twenty founders start with seven energy units each. Each agent senses local and adjacent stock, can pay to move, predicts a bit from a patch cue, and receives feedback after acting. Two patches require the previous cue. The season changes the reward mapping. A correct answer can draw up to 2.10 stock units, an incorrect answer up to 0.45. Competition therefore affects whether correct predictions yield energy. Sharing moves energy between agents on the same patch. Maintenance, movement, recognition and reproduction consume energy. A newborn receives four energy units and its parent spends 4.6. Population is capped at forty. The species space has four binary loci for innate cue bias, memory access, defence and sharing.

All ecology agents have four learned scalars. The conventional policy updates a cue-table entry. The neural variant uses a bounded tanh readout with signed prediction error and a gain dependent on surprise. Learned state starts at zero in newborns except in the acquired-weight arm. Genomes mutate separately. The common-garden supplement instead executes the licensed Sonapse-LAB softmax readout with four features and two output classes. No pretrained checkpoint enters these trials.

The abstract token hazard sets a persistent binary status on a patch encounter. An agent with the defence trait remembers the token and can reduce later damage from the same token. The weather control uses the same encounter schedule, damage scale and recovery probability, with recognition disabled. Realized dose depends on movement, persistence and survival. The model has no transmission between organisms. There are no biological sequences or biological intervention parameters.

## Experimental design and statistics

A nine-world pilot preceded the freeze. The primary matrix crossed three controllers, two founder regimes and two climate regimes in twelve independently seeded blocks (144 worlds). A common shock at tick 32 removed three quarters of stored patch resources and agents whose IDs were divisible by five. Five low-supply ticks followed. Changing worlds also shifted season. Controllers ended at tick 48. Rigid preservation rewards similarity to a reference founder and suppresses mutation. Diversity preservation favors scarce eligible genotypes by inverse live genotype count. Ordinary evolution uses random priority among energy-eligible parents. Scripted and learned alternatives and factor sensitivities occupied 41 additional cells of eight worlds each.

The endpoint averages living agents over ticks 32–63, retaining zeros. We computed a within-seed difference and resampled twelve differences 20,000 times for a percentile interval. We enumerated all 4,096 sign flips as an exchangeability-based sensitivity calculation. Organisms, decisions, births and time points supply no additional independent replicates. Secondary means are descriptive. Recovery requires reaching the preceding four-tick population mean and is right-censored at the observation boundary.

The terminal task gives each surviving clone 16 trials of balanced cue pairs in a seeded order, with a fixed temporal-equivalence rule. First-four accuracy includes early learning. Late accuracy measures subsequent adaptation. The rule reuses binary primitives from the ecology, and trials to a streak of three is a noisy learning-speed proxy. Distinct valid cue/action/context tuples measure solution coverage. They cannot establish general intelligence or open-ended creativity.

## Measured results

| Initial diverse population, changing climate | Post-shock population | Worlds surviving | Recovered by cutoff | Accuracy after release | First four / later probe accuracy |
|---|---:|---:|---:|---:|---:|
| Unrestricted | 9.55 | 12/12 | 4/12 | 0.66 | 0.51 / 0.55 |
| Rigid | 8.61 | 12/12 | 4/12 | 0.68 | 0.52 / 0.50 |
| Diversity | 8.40 | 11/12 | 1/12 | 0.62 | 0.46 / 0.52 |

The preregistered mean difference was −0.216 (interval −1.068 to +0.805, sign-flip p = 0.693). Individual differences ranged from −2.625 to +4.156 organisms. Three of twelve favored diversity preservation. The interval against unrestricted evolution also crossed zero (−2.919 to +0.542). Neither baseline comparison passed the prespecified review threshold. The control-free final phase and transfer probe revealed no consistent advantage across endpoints.

![Population differences for all twelve independent worlds](../results/primary.svg)

In stable homogeneous worlds, diversity and rigid controllers averaged 12.26 and 12.72 post-shock organisms respectively. In unrestricted changing worlds, diverse founders averaged 9.55 versus 5.47 with homogeneous founders. Founder composition also shifts mean trait values, especially initial bias and defence, so this difference cannot identify a pure effect of diversity.

In the eight-seed controls, hazard-free worlds averaged 17.62 post-shock organisms. With recognition cost 0.02, token frequencies 0.07, 0.19 and 0.38 yielded 15.04, 9.24 and 6.32. Weather at the same frequencies and cost yielded 13.46, 4.93 and 1.38. Increasing the maintenance trade-off from 0 to 1.2 reduced mean population from 9.26 to 3.76. Increasing damage from 0.8 to 2.8 reduced it from 11.79 to 3.77. The rules directly charge agents for adversity, and survival is sensitive to those charges. These results give no support here for an inherent benefit of adversity.

An additional exploratory control calibrated weather damage against token loss per live decision on six separate development seeds. Among six candidate scales, 1.2 was closest to the token reference of 1.6. On eight fresh paired seeds, mean realized losses were 0.351 for tokens and 0.366 for weather. The post-shock population difference favored tokens by 1.45 organisms (paired interval 0.56 to 2.30). Matching mean loss approximately still leaves differences in the timing, distribution and conditional predictability of damage. The comparison cannot identify a cognitive benefit of adversity.

The neutral, novelty, within-generation quality-diversity and learned-controller arms averaged 8.30, 8.43, 8.13 and 7.61 post-shock organisms. Successful-tuple means were 22.88, 22.63, 22.63 and 21.50 out of 24. Novelty selection had little room to improve coverage. Acquired table weights increased mean population descriptively from 8.30 to 8.68, but late probe accuracy fell from 0.51 to 0.44. For the neural variant the corresponding changes were 8.33 to 8.46 and 0.59 to 0.56. Gross harvest per action and welfare measures are available for every cell in the condition table.

## Independent supplementary assays

The common garden gave each of four members one labeled decision per tick for 48 ticks and 32 total readout parameters per group. With short-horizon role assignment, all-four-correct rates averaged 0.177 in isolated fixed assignments, 0.161 for collaborative homogeneous workers and 0.297 for modular workers. Under the changed rule, individual accuracies were 0.582, 0.595 and 0.564. Collective and individual performance rankings differ. These eight-seed comparisons change feature access by design and are exploratory.

A separate, two-stock allocation game compared one-step and six-step expected-value planning under identical public transition assumptions. Mean deliveries were 150.38 for one-step throughput optimisation and 162.13 for six-step throughput optimisation. Introducing buffer and reliability terms gave 162.13 at either horizon. Six-step search uses extra model evaluations; the supplementary comparison matches external observations and action slots. No claim of compute-matched planner superiority follows.

The interdependent production game compared fixed and discoverable routes over eight paired seeds. Flexible routes delivered an additional 113.00 units (95% paired bootstrap interval 112.25–113.75). These alternatives were authored in advance. Discovery selected a feasible catalog entry and cannot demonstrate invention. See the scenario report for why this result is stronger and mechanically narrower than the ecological contrast.

## Limitations and generalisation

Small samples, family-correlated survival, finite behavioral descriptors, shock timing, and forced controller release limit interpretation. The ID-based loss rule can correlate with birth order. A rigid policy bundles mutation suppression with a preferred reference phenotype. Null results do not establish equivalence. Per-world exposure varies with survival, and empty worlds score zero on aggregated probe accuracy. The eight-seed sensitivity comparisons share a baseline and are underpowered for interactions. Causal claims about natural evolution would require independently justified mechanisms, measured costs and inheritance parameters, longitudinal population evidence and replication across environments and model families. Adaptive cognition would also require validated, independent tasks beyond this binary cue family.

## Reproducibility and AI assistance

The repository supplies the frozen protocol, source hashes, machine manifest, per-world checkpoints, population-level tables, analysis, replay and tests. The README provides commands. Codex implemented and ran the experiments and prepared this report. Counts, intervals and figures come from executable analysis. Training used zero external teacher calls. All controller judgments were automatic. This report has not undergone independent scientific review.

