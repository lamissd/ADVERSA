# ADVERSA: Project Description and Plan

**Adaptive Multi-Agent Cybersecurity Simulation and Learning Framework**
Second-year engineering project, ENSI

| Field | Value |
|---|---|
| Students | Lamiss Dachraoui, Yasmine Benkhalifa |
| Supervisor | Prof. Mariem Bouchaala |
| Period | 21 December 2026 to 30 May 2027 (23 weeks) |
| Effort | 6 to 10 hours per student per week |
| Version | 0.4, 19 December 2026 |
| Status | Defenders partly trained; simulation not started |

---

## 1. The project in one paragraph

Intrusion detection models do not all fail in the same way. In our first experiments, supervised models detect known attacks almost perfectly but miss some unseen variants, while a model trained on normal traffic detects some of those variants but misses most known attacks. ADVERSA builds a **simulated enterprise** where attackers send traffic, several **defenders** try to detect it, an **evaluator** records how well each defender does on each attack type, and a **selector** uses these records to choose the best defender for the current situation.

## 2. Main question

> Can a selector that chooses between specialised defenders detect more attacks, with fewer false alarms, than using a single defender, especially when some attacks were not seen in training?

A negative answer is a valid result if it is measured and explained.

Selecting among specialised defenders already exists in prior work (for example in CybORG and the CAGE challenges). We do not claim the idea as new. Our contribution is our own implementation, on real traffic data, and the study of where it works and where it fails.

## 3. How the system works

The system has two stages.

### Stage 1: preparation (no simulation needed)
```mermaid
flowchart LR
    D[(Dataset, Part A)] --> T1[Train Defender 1: Random Forest]
    D --> T2[Train Defender 2: Auto-encoder]
    T1 --> E[Evaluator]
    T2 --> E
    V[(Dataset, Part B)] --> E
    E --> DB[(Database: results per defender and attack type)]
```

### Stage 2: simulation
```mermaid
flowchart LR
    R[Red agents] -->|attack type| ENV[Environment]
    ENV -->|batch of 20 flows| S[Selector]
    S -->|reads| DB[(Database)]
    S -->|chooses| B[Defender]
    ENV --> B
    B -->|alerts| EV[Evaluator]
    ENV -->|true labels| EV
    EV -->|score| S
    EV -->|score| R
```

**Rule:** the true labels are used only by the evaluator. Defenders and selector never see them when deciding.

## 4. Components

| Component | What it is | Learns? | Status |
|---|---|---|---|
| Defender 1 | Random Forest, trained on normal and attack traffic | Yes, from dataset | Prototype tested |
| Defender 2 | Auto-encoder, trained on normal traffic only | Yes, from dataset | Prototype tested, unstable |
| Evaluator | Compares alerts with true labels, computes metrics | No | Not started |
| Database | SQLite table: detector, attack, recall, false-positive rate, time | No | Not started |
| Environment | Builds batches of 20 flows from real dataset rows; later adds hosts and their state | No | Not started |
| Red 1 | Fixed attack sequence | No | Not started |
| Red 2 | Chooses techniques; random first, then a bandit | Yes, in simulation | Not started |
| Selector | Guesses the attack type, then reads the database | Yes, in simulation | Not started |
| Visual replay | HTML page replaying logged episodes | No | Optional |

## 5. Data

**Dataset:** CIC-IDS2017, improved version (Liu, Engelen et al., 2022). The final choice, and whether to add a second dataset, will be discussed with the supervisor.

**Attack families:** port scan, brute force, DoS (including DDoS), botnet. Web attacks are kept for a possible final test.

**Unseen variants:** SSH-Patator, DoS Slowloris, DoS Slowhttptest and DDoS never appear in the training of the defenders.

**Inputs:** flow features only. IP addresses, ports and timestamps are removed so that models do not memorise them.

| Part | Use | Rule |
|---|---|---|
| A (60%) | Train the defenders | |
| B (20%) | Measure the defenders, fill the database, train the selector | |
| C (20%) | Final test | Used once, at the end |

Unseen-variant rows are split between B and C, never A.

## 6. Results so far

Five-seed experiment, recall in percent (mean ± standard deviation), validation data. Details in `results.md`.

| Attack | Random Forest | Auto-encoder |
|---|---|---|
| Known attacks (DoS Hulk, FTP-Patator, Portscan) | about 100 | 3 to 22, unstable |
| DoS Slowloris (unseen) | 0 | 82 ± 18 |
| DoS Slowhttptest (unseen) | 0 | 79 ± 20 |
| SSH-Patator (unseen) | 0 | 0 |
| False-positive rate | 0.01 | 0.97 |

**Findings**
1. Each defender is strong where the other is weak, so a selector has a real task.
2. No model detects SSH-Patator.
3. The anomaly detectors vary a lot between seeds. This must be understood before their results go into the database.

## 7. Build order

| Phase | What we build | Done when |
|---|---|---|
| 1 | Final choice of data and defenders | Decisions written in `docs/` |
| 2 | Trained defenders, saved with `train_defenders.py` | Models reload and give the same results |
| 3 | Evaluator and database | Database filled from Part B |
| 4 | Environment and Red 1 | Same seed gives the same episode and log |
| 5 | Attack-type classifier and selector | Selector beats random choice on Part B |
| 6 | Red 2 techniques and learning | Compared with random technique choice |
| 7 | Final experiments on Part C | All tables and figures generated by one script |
| 8 | Report, demo, defence | Delivered |

## 8. Weekly planning

Student 1 works mainly on models, database and selector. Student 2 works mainly on data source, environment and red agents. Each reviews the other's code.

| Week | Starts | Student 1 | Student 2 | Output |
|---|---|---|---|---|
| 1 | 21 Dec | Meet supervisor; write decisions | Clean repository, `requirements.txt`, Docker files | Choices frozen |
| 2 | 28 Dec | Run `train_defenders.py` on chosen data | Document data splits | Saved models |
| 3 | 4 Jan | Investigate auto-encoder instability | Update `results.md` | Cause found or limit documented |
| 4-5 | 11 Jan | Light weeks (exams assumed): reading, notes | Light weeks: reading, notes | |
| 6 | 25 Jan | Database schema | Evaluator metrics | Evaluator works |
| 7 | 1 Feb | Fill database from Part B | Data source and environment v1 | **M1: database filled** |
| 8 | 8 Feb | Check database, tables | Red 1, logging, tests | Reproducible episode |
| 9 | 15 Feb | Attack-type classifier | Environment: batches with attack ratios | Classifier accuracy measured |
| 10 | 22 Feb | Selector v1 (database lookup) | Baselines: random, fixed, both together | Selector runs |
| 11 | 1 Mar | Selector experiments on Part B | Experiment runner | **M2: working core** |
| 12 | 8 Mar | Selector improvements | Enterprise layer: hosts and states | Simple host model |
| 13 | 15 Mar | Red 2 techniques (random) | Scenarios: drip, chameleon, diversion | Scenario results |
| 14 | 22 Mar | Red 2 bandit | Experiments with several seeds | Red 2 vs random |
| 15 | 29 Mar | Optional: second dataset test | Optional: second dataset test | Cross-dataset table |
| 16 | 5 Apr | Final run on Part C | Figures and tables | **M3: results frozen** |
| 17 | 12 Apr | Code freeze, cleanup | Optional: visual replay | Frozen code |
| 18 | 19 Apr | Report: method, defenders | Report: environment, results | Chapters drafted |
| 19 | 26 Apr | Full draft | Figures | Draft to supervisor |
| 20 | 3 May | Corrections | Corrections | Revised report |
| 21 | 10 May | Slides | Demo preparation | **M4: report final** |
| 22 | 17 May | Rehearsal | Rehearsal | |
| 23 | 24 May | Buffer | Buffer | **Delivery** |

Dates must be checked against the ENSI calendar. The exam weeks are an assumption.

**If we are late**, drop in this order: visual replay, second dataset, Red 2 bandit, enterprise host layer. The core (defenders, evaluator, database, environment, selector) stays.

## 9. Evaluation

**Baselines:** random choice, always Defender 1, always Defender 2, both defenders active together, and the best possible choice per batch (upper reference).

**Metrics:** recall, precision, false-positive rate, score, selection accuracy, time per batch.

Score per batch: `0.7 × recall + 0.3 × (1 − false-positive rate)`. For batches without attacks: `1 − false-positive rate`. The weights are a choice and must be justified.

**Protocol:** at least 5 seeds, mean and standard deviation, at least 200 batches per scenario. Part C is used once.

## 10. Risks

| Risk | Mitigation |
|---|---|
| Auto-encoder results vary between seeds | Investigate first; report variability; compare with other anomaly detectors |
| Selector cannot guess the attack type | Measure classifier accuracy early (week 9) |
| One defender is best everywhere | Check the database in week 7; adjust defenders or scenarios |
| No model detects SSH-Patator | Document as a limit; test features over several flows |
| Small classes (botnet, Slowhttptest) | Report row counts and variability |
| Data leakage | Fixed splits, identifiers removed, Part C untouched |
| Exams and workload | Light weeks in January, early code freeze |
| Scope growth | Core first, optional work only if on schedule |

## 11. Questions for the supervisor

1. Which dataset (or datasets) should we use?
2. Is it acceptable to build our own simulation rather than build on CybORG, citing it as related work?
3. Is the scope adequate for a second-year project?
4. Which deadlines and deliverable formats apply?

## 12. Repository structure

```text
ADVERSA/
├── README.md
├── PROJECT.md
├── requirements.txt
├── Dockerfile
├── docs/             # decisions, results.md
├── src/              # experiment scripts, then environment, agents, selector, evaluation
├── models/           # saved defenders (not committed if large)
├── data/             # dataset (never committed)
└── results/          # tables, logs
```

## 13. Limits of the project

- Laboratory traffic from public datasets, not a real enterprise.
- The attack mixtures and the host model are synthetic and simple.
- Defensive responses only change the state of the simulation.
- No real system is attacked.
- Results do not prove real-world performance.
