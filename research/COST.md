# Resource and usage account

Host inventory before the pilot found eight logical CPUs, 16,756,944,896 bytes of physical RAM, about 21.1 GB free disk and a Qualcomm Adreno X1-45 GPU. Python 3.12.10 ran serially on CPU. No accelerator, cloud service, external teacher or paid API was used. Package pins are in requirements.txt.

| Stage | Measured cost |
|---|---|
| First smoke | 0.020 s wall time including checkpoint |
| First nine-world pilot | 0.266 s wall time |
| Repeated smoke and pilot with terminal clone probe | 0.017 s and 0.232 s |
| Frozen primary, 144 worlds | 7.55 s wall time including checkpointing |
| Exploratory controls, 328 worlds | 16.34 s wall time including checkpointing |
| Measured simulation time in all 482 current checkpoints | 18.39 s summed wall-clock world timers |
| Largest world simulation time among primary and controls | 0.164 s |
| Compressed size of the 482 current world records | 1,959,996 bytes |
| Example process memory measurement | 42,520,576 bytes peak working set in a separate detailed-world run, including imports and the profiling library |
| Complete primary resume verification | 1.63 s to validate all 144, zero recomputed |

The 600 s stage and 8 s per-world runtime limits are checked at world boundaries. The storage cap is checked before a checkpoint is installed. The 192 MiB memory value is a planning target assessed by profiling; it is not an operating-system-enforced allocation limit. Model state is capped by population, tick count, four learned weights per agent and finite descriptor counts. The snapshot files contain raw observations and automatic policy decisions. Upstream research retrieval occurred before experiments. Those unmetered read-only lookups are separate from the training budget of zero teacher calls.

A separate realized-damage calibration used 42 development worlds and 16 fresh test worlds. Supplemental work also added 16 production games (at most 416 worker slots per game), 48 garden groups (9,216 labeled updates in total) and 32 allocation games (48 actions per game). The common garden's NumPy gradient head uses more floating-point operations than the core table learner. Six-step allocation search cached 506 distinct decision states across horizon and objective conditions in the measured batch. World timers exclude scientific source inspection, implementation, tests, confidence interval computation, PDF export and browser verification. End-to-end energy consumption was not measured.

