# Experimental Results — UNSW-NB15

## 1. Setup

- **Dataset:** UNSW-NB15, official partitioned files (training set 175,341 rows, testing set 82,332 rows)
- **Cleaning:** `id` removed, exact duplicates removed (training 175,341 → 107,740 rows; testing 82,332 → 55,945), then the 940 flows present in both files removed from the testing file (55,005 rows)
- **Inputs:** 36 numeric columns. Removed: `id`, `attack_cat`, `label`, the three categorical columns (`proto`, `service`, `state`) and the three TTL columns (`sttl`, `dttl`, `ct_state_ttl`)
- **Models:** Random Forest (100 trees), neural network (two hidden layers, 64 and 32, standardised inputs), auto-encoder (32-8-32, up to 60 iterations), Isolation Forest (200 trees)
- **Sampling:** none, all rows are used
- **Split:** 70% training, 30% validation, taken from the training file and stratified by attack category. Every model is also evaluated on the official testing file, which is never used for training.

| Category | Rows (training file, after cleaning) |
| --- | --- |
| Normal | 51,890 |
| Exploits | 19,844 |
| Fuzzers | 16,150 |
| Reconnaissance | 7,522 |
| Generic | 4,181 |
| DoS | 3,806 |
| Analysis | 1,594 |
| Backdoor | 1,535 |
| Shellcode | 1,091 |
| Worms | 127 |

**Differences with the CIC-IDS2017 experiments:** UNSW-NB15 has an official testing file, so each model is evaluated twice (internal validation and official test). It has no IP addresses or ports, so there is no destination-port leak to remove. The hidden categories in experiment 2 are different attack types, not variants of a known family.

## 2. Experiment 1: random split

All attack categories appear in training, validation and test. Values are in percent.

| Metric | Val rows | Test rows | RF validation | RF test | NN validation | NN test |
| --- | --- | --- | --- | --- | --- | --- |
| False-positive rate |  |  | 8.60% | **26.03%** | 10.28% | **26.93%** |
| Precision |  |  | 92.26% | 69.96% | 90.74% | 68.61% |
| Recall (all attacks) |  |  | 95.20% | 96.88% | 93.59% | 94.05% |
| F1 |  |  | 93.71% | 81.25% | 92.14% | 79.34% |
| Recall, Analysis | 478 | 438 | 89.75% | 97.26% | 87.24% | 99.77% |
| Recall, Backdoor | 461 | 345 | 100.00% | 100.00% | 99.35% | 99.71% |
| Recall, DoS | 1,142 | 1,694 | 99.74% | 99.41% | 99.21% | 99.29% |
| Recall, Exploits | 5,953 | 7,590 | 99.40% | 98.93% | 98.79% | 98.64% |
| Recall, Fuzzers | 4,845 | 4,810 | 85.41% | 88.61% | 81.30% | 78.48% |
| Recall, Generic | 1,254 | 3,418 | 99.92% | 99.97% | 99.84% | 97.66% |
| Recall, Reconnaissance | 2,257 | 2,469 | 99.82% | 99.80% | 99.34% | 99.07% |
| Recall, Shellcode | 327 | 365 | 98.78% | 99.18% | 98.17% | 98.90% |
| Recall, Worms | 38 | 44 | 100.00% | 100.00% | 100.00% | 100.00% |

**Problems:**

1. The false-positive rate is about three times higher on the official test (26 to 27%) than on the internal validation (9 to 10%). Precision drops from about 92% to about 69%.
2. Recall stays high on the official test, so the difference is in false alarms, not in missed attacks.
3. Fuzzers is the weakest category for both models (78 to 89%).
4. Worms has only 38 and 44 rows, so its 100% is not reliable.

## 3. Experiment 2: hidden attack categories

Fuzzers, Backdoor and Shellcode were removed from training. The validation part contains 30% of the seen rows plus all rows of the hidden categories. Values are recall in percent.

| Attack | Seen in training | Val rows | Test rows | RF validation | RF test | NN validation | NN test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Analysis | Yes | 478 | 438 | 88.49% | 95.66% | 94.35% | 87.67% |
| DoS | Yes | 1,142 | 1,694 | 98.95% | 98.11% | 98.07% | 96.04% |
| Exploits | Yes | 5,953 | 7,590 | 98.27% | 98.06% | 97.56% | 96.86% |
| Generic | Yes | 1,254 | 3,418 | 99.68% | 99.41% | 99.12% | 76.59% |
| Reconnaissance | Yes | 2,257 | 2,469 | 99.56% | 99.19% | 98.14% | 98.26% |
| Worms | Yes | 38 | 44 | 97.37% | 100.00% | 97.37% | 95.45% |
| Backdoor | **No** | 1,535 | 345 | 99.67% | 99.42% | 99.48% | 91.01% |
| Shellcode | **No** | 1,091 | 365 | 91.66% | 94.52% | 96.98% | 96.44% |
| Fuzzers | **No** | 16,150 | 4,810 | 18.70% | 40.29% | 31.37% | 48.07% |
| False-positive rate |  |  |  | 1.64% | **6.21%** | 3.54% | **13.52%** |
| Precision |  |  |  | 98.48% | 89.56% | 97.11% | 79.21% |
| Recall (all attacks) |  |  |  | 55.14% | 85.21% | 61.96% | 82.31% |
| F1 |  |  |  | 70.70% | 87.33% | 75.65% | 80.73% |

The overall recall on the validation part is dominated by Fuzzers, which provides 16,150 of its attack rows.

### Effect of hiding a category (official test)

| Measure | RF, seen (exp. 1) | RF, hidden (exp. 2) | NN, seen (exp. 1) | NN, hidden (exp. 2) |
| --- | --- | --- | --- | --- |
| Backdoor recall | 100.00% | 99.42% | 99.71% | 91.01% |
| Shellcode recall | 99.18% | 94.52% | 98.90% | 96.44% |
| Fuzzers recall | 88.61% | 40.29% | 78.48% | 48.07% |
| False-positive rate | 26.03% | 6.21% | 26.93% | 13.52% |

**Problems identified:**

1. **Fuzzers is missed when unseen** (recall 40 to 48% on the test, 19 to 31% on the validation).
2. **Backdoor and Shellcode are still detected when unseen** (91 to 99%).
3. **The two models fail in the same place** (Fuzzers). The neural network detects more Fuzzers (48% against 40%) but has twice the false-positive rate.
4. **The neural network is less stable on the test file**: Generic falls from 99.12% (validation) to 76.59% (test), and Backdoor from 99.48% to 91.01%.
5. **Hiding Fuzzers reduces the false-positive rate** from 26% to 6% for the Random Forest, but experiments 1 and 2 are not directly comparable (different training sets, default threshold).

## 4. Possible explanations (not yet verified)

- Fuzzers flows may look like normal flows, so learning them pushes the models to accuse normal traffic. This would explain both the low recall when hidden and the drop in false alarms.
- The drop in false alarms may also come from the change in class balance: removing 16,150 attack rows makes normal traffic a larger share of training.
- Backdoor and Shellcode may be detected because they resemble learned attacks such as Exploits.
- The gap between validation and test may come from near-identical flows of the same capture session landing on both sides of a random split.
- Experiment 2 hides three categories at once. Their effects should be tested separately.

## 5. Limits

One random seed, one dataset, laboratory-generated traffic, models not tuned. The neural network receives standardised but not log-transformed inputs, although some columns reach 10^9. Cleaning removed 39% of the training rows, mostly repeated attack flows (Generic went from about 40,000 to 4,181 rows).

## 6. Experiment 3: anomaly detectors

Same split as experiment 2. Both detectors learn from normal traffic only. The alert threshold is the 99th percentile of the error (or score) on held-out normal rows. Every attack is unseen by these detectors; the column below marks the categories also hidden from the supervised models.

| Attack | Hidden from supervised | Val rows | Test rows | Auto-encoder validation | Auto-encoder test | Isolation Forest validation | Isolation Forest test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Analysis | No | 478 | 438 | 6.07% | 2.05% | 0.00% | 0.46% |
| Backdoor | **Yes** | 1,535 | 345 | 8.53% | 5.22% | 0.20% | 0.29% |
| DoS | No | 1,142 | 1,694 | 9.54% | 9.74% | 0.61% | 0.47% |
| Exploits | No | 5,953 | 7,590 | 12.15% | 8.80% | 0.18% | 0.17% |
| Fuzzers | **Yes** | 16,150 | 4,810 | 3.24% | 2.79% | 0.56% | 0.58% |
| Generic | No | 1,254 | 3,418 | 56.86% | 36.92% | 44.02% | 28.70% |
| Reconnaissance | No | 2,257 | 2,469 | 3.41% | 2.15% | 0.09% | 0.04% |
| Shellcode | **Yes** | 1,091 | 365 | 1.01% | 0.00% | 0.00% | 0.00% |
| Worms | No | 38 | 44 | 18.42% | 15.91% | 2.63% | 2.27% |
| False-positive rate |  |  |  | 1.05% | 1.82% | 1.12% | 0.93% |
| Precision |  |  |  | 93.41% | 78.96% | 79.19% | 76.61% |
| Recall (all attacks) |  |  |  | 7.77% | 10.94% | 2.23% | 4.89% |
| F1 |  |  |  | 14.35% | 19.22% | 4.33% | 9.19% |

The false-positive rate stays close to the 1% target on both files, so the normal traffic of the test file resembles the normal traffic of the training file.

## 7. Comparison of all four detectors (official test, recall)

Random Forest and neural network come from experiment 2 (three categories hidden).

| Attack | Random Forest | Neural network | Auto-encoder | Isolation Forest |
| --- | --- | --- | --- | --- |
| Generic | **99.41%** | 76.59% | 36.92% | 28.70% |
| Reconnaissance | **99.19%** | 98.26% | 2.15% | 0.04% |
| DoS | **98.11%** | 96.04% | 9.74% | 0.47% |
| Exploits | **98.06%** | 96.86% | 8.80% | 0.17% |
| Analysis | **95.66%** | 87.67% | 2.05% | 0.46% |
| Worms | **100.00%** | 95.45% | 15.91% | 2.27% |
| Backdoor (hidden) | **99.42%** | 91.01% | 5.22% | 0.29% |
| Shellcode (hidden) | 94.52% | **96.44%** | 0.00% | 0.00% |
| Fuzzers (hidden) | 40.29% | **48.07%** | 2.79% | 0.58% |
| False-positive rate | 6.21% | 13.52% | 1.82% | 0.93% |
| F1 | **87.33%** | 80.73% | 19.22% | 9.19% |

## 8. Findings

1. **The Random Forest is the best detector** in experiment 1 (F1 81.25% against 79.34% on the test) and in experiment 2 (F1 87.33% against 80.73%, with half the false-positive rate).
2. **Both supervised models are strong on known attacks** (about 96 to 100%), except Analysis and Fuzzers.
3. **Fuzzers is the open limit**: 88.61% (Random Forest) when learned, 40.29% when hidden.
4. **Backdoor and Shellcode generalise** to unseen training, so generalisation depends on the resemblance to learned attacks.
5. **The anomaly detectors detect almost nothing** (recall 11% and 5% on the test). Only Generic is partly detected (37% and 29%), and the supervised models already detect it at about 99%.
6. **Unlike the CIC-IDS2017 results**, no anomaly detector detects an attack that the supervised models miss, so a selector has almost nothing to gain from the anomaly detectors on this dataset. The only small complementarity is the neural network on hidden Fuzzers, at the price of more false alarms.
7. **A random split is optimistic**: the false-positive rate of the supervised models triples on the official test.
8. **Numeric columns are enough**: with 36 numeric columns and no TTL, the Random Forest scores 69.96% precision, 96.88% recall and 26.03% false-positive rate on the test, almost the same as with the categorical columns (70.06%, 97.27%, 26.01% in the main notebook).

## 9. Limits and caution

- One random seed, no repetition yet.
- The official testing file was used to report every result, so it is no longer an untouched final test set.
- Worms (38 and 44 rows), Backdoor (345 on the test) and Shellcode (365 on the test) are small classes.
- The reasons given for the behaviour of Fuzzers and for the change in false alarms are hypotheses, not tested.
- The auto-encoder stopped at most after 60 iterations and its convergence was not checked.
- Thresholds of the anomaly detectors target about 1% false alarms and were not tuned.
- Comparisons at the default decision threshold are not comparisons at equal false-positive rate.

## 10. Complement: XGBoost in the main notebook

Trained with categorical columns and without TTL, threshold set for a 10% false-positive rate on the validation. Test results: precision 67.71%, recall 97.05%, F1 79.77%, false-positive rate 28.96%. The Random Forest with the same threshold rule gives 68.11%, 97.77%, 80.29% and 28.64%. XGBoost brings no gain on the test. On the test, a score above 0.99 corresponds to 99.7% real attacks (12,355 flows), a score between 0.9 and 0.99 to 81% (5,696 flows) and a score between 0.7 and 0.9 to 39% (5,941 flows).

## 11. Next steps

1. Repeat experiments 1 to 3 with 5 seeds and report mean and standard deviation.
2. Compare detectors at equal false-positive rate (AUC, recall at 1%, 5% and 10% false alarms).
3. Hide the categories one at a time (Fuzzers alone, Exploits alone, Backdoor and Shellcode) to separate the effect of resemblance from the effect of class balance.
4. Test a log transformation of the inputs for the neural network.
5. Build the evaluator database (recall and false-positive rate per defender and attack).
6. Test whether the attack type can be recognised without the label.
7. Keep a final test set not used for any choice: the telemetry generated by the CyberArena laboratory.
