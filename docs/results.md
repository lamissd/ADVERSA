# Experimental Results

## 1. Setup
- **Dataset:** CIC-IDS2017, improved version (Liu, Engelen et al.)
- **Models:** Random Forest (100 trees) and neural network (two hidden layers, 64 and 32)
- **Sampling:** at most 20,000 rows per family and per file
- **Split:** 70% training, 30% validation (unseen variants are all in validation)

| Family | Rows selected |
|---|---|
| Normal | 100,000 |
| DoS (includes DDoS) | 40,000 |
| Port scan | 40,000 |
| Brute force | 6,933 |
| Botnet | 736 |

## 2. Experiment 1: random split
All attack variants appear in both training and validation.

| Metric | Random Forest | Neural network |
|---|---|---|
| False-positive rate | 0.01% | 0.03% |
| Recall, botnet | 100% | 100% |
| Recall, brute force | 100% | 99.86% |
| Recall, DoS | 100% | 100% |
| Recall, port scan | 99.96% | 99.82% |

**Problem:** both models are almost perfect, so this test cannot separate them. A likely reason is that validation rows are very similar to training rows.

## 3. Experiment 2: unseen variants
SSH-Patator, DoS Slowloris, DoS Slowhttptest and DDoS were removed from training. The destination port was also removed from the inputs.

| Attack | Seen in training | Validation rows | Random Forest | Neural network |
|---|---|---|---|---|
| Botnet | Yes | 221 | 100% | 100% |
| DoS GoldenEye | Yes | 258 | 100% | 100% |
| DoS Hulk | Yes | 5,545 | 100% | 100% |
| FTP-Patator | Yes | 1,192 | 100% | 100% |
| Portscan | Yes | 6,059 | 99.97% | 99.95% |
| Infiltration - Portscan | Yes | 5,941 | 99.88% | 99.78% |
| DDoS | **No** | 20,000 | 99.88% | 99.72% |
| DoS Slowhttptest | **No** | 214 | 0% | 5.14% |
| DoS Slowloris | **No** | 443 | 0% | 0.45% |
| SSH-Patator | **No** | 2,961 | 0% | 0% |
| False-positive rate | | | 0.00% | 0.01% |

Values are recall. A rate shown as 0.00% is rounded.

## 4. Problems identified
1. **Unseen variants are missed.** Both models miss almost all SSH brute force, Slowloris and Slowhttptest.
2. **The two models fail in the same places.** A selector between them has almost nothing to gain.
3. **A random split gives an optimistic picture** compared with testing on unseen variants.
4. **Some classes are small**, for example botnet with 221 validation rows.

## 5. Possible explanations (not yet verified)
- The unseen attacks may produce flows that differ from the variants learned.
- DDoS may be detected because it resembles learned DoS traffic.
- Looking at one flow at a time may hide repeated or slow behaviour.
- Experiment 2 changed two things at once (unseen variants and no destination port). Their effects should be tested separately.

## 6. Limits
One random seed, one dataset, laboratory traffic. The models were not tuned.

## 7. Experiment 3: anomaly detectors
Same split as experiment 2. Both detectors learn from normal traffic only. The alert threshold is the 99th percentile of the error (or score) on held-out normal rows.

| Attack | Seen in training | Rows | Auto-encoder | Isolation Forest |
|---|---|---|---|---|
| Botnet | Yes | 221 | 6.79% | 2.26% |
| DDoS | **No** | 20,000 | 1.58% | 0% |
| DoS GoldenEye | Yes | 258 | 3.88% | 0% |
| DoS Hulk | Yes | 5,545 | 1.95% | 0% |
| DoS Slowhttptest | **No** | 214 | 65.42% | 0% |
| DoS Slowloris | **No** | 443 | 87.81% | 0% |
| FTP-Patator | Yes | 1,192 | 0% | 0% |
| Infiltration - Portscan | Yes | 5,941 | 53.53% | 69.55% |
| Portscan | Yes | 6,059 | 1.19% | 77.67% |
| SSH-Patator | **No** | 2,961 | 0% | 0% |
| False-positive rate | | | 0.74% | 0.95% |

"Seen" means seen by the supervised models. The anomaly detectors never train on attacks.

## 8. Comparison of all four detectors (recall)

| Attack | Random Forest | Neural network | Auto-encoder | Isolation Forest |
|---|---|---|---|---|
| DoS Slowloris | 0% | 0.45% | **87.81%** | 0% |
| DoS Slowhttptest | 0% | 5.14% | **65.42%** | 0% |
| DoS Hulk | **100%** | **100%** | 1.95% | 0% |
| DDoS | **99.88%** | 99.72% | 1.58% | 0% |
| Portscan | **99.97%** | 99.95% | 1.19% | 77.67% |
| FTP-Patator | **100%** | **100%** | 0% | 0% |
| SSH-Patator | 0% | 0% | 0% | 0% |
| False-positive rate | 0.00% | 0.01% | 0.74% | 0.95% |

## 9. Findings
1. The supervised models are strong on known attacks and on DDoS, but miss slow DoS attacks.
2. The auto-encoder detects slow DoS attacks that the supervised models miss, but little else. This gives a selector a real choice.
3. The Isolation Forest is useful on port scans only.
4. **No detector catches SSH-Patator.** This is an open limit.

## 10. Limits and caution
- One random seed, validation data only, no separate final test set yet.
- The auto-encoder stopped before convergence (maximum of 60 iterations).
- Slowhttptest has only 214 rows.
- The reason why slow attacks stand out is a hypothesis, not tested.
- Auto-encoder and Isolation Forest thresholds target about 1% false alarms and have not been tuned.

## 11. Experiment 4: repetition with 5 seeds
Script `multi_seed_experiment.py`, seeds 0 to 4. The sampled rows stay the same; the training/validation split and the models change with the seed. Auto-encoder: up to 150 iterations. Values are recall in percent, mean ± standard deviation.

| Attack | Auto-encoder | Isolation Forest | Neural network | Random Forest |
|---|---|---|---|---|
| Botnet | 4.98 ± 1.43 | 1.0 ± 1.37 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| DDoS (unseen) | 18.47 ± 34.46 | 0.0 ± 0.0 | 98.91 ± 1.95 | 99.86 ± 0.05 |
| DoS GoldenEye | 3.37 ± 2.44 | 0.0 ± 0.0 | 99.53 ± 0.4 | 99.65 ± 0.58 |
| DoS Hulk | 2.94 ± 2.0 | 0.0 ± 0.0 | 99.99 ± 0.01 | 99.99 ± 0.01 |
| DoS Slowhttptest (unseen) | 79.35 ± 20.14 | 4.02 ± 5.11 | 5.42 ± 3.96 | 0.0 ± 0.0 |
| DoS Slowloris (unseen) | 82.21 ± 17.82 | 19.19 ± 26.28 | 19.68 ± 25.63 | 0.0 ± 0.0 |
| FTP-Patator | 20.0 ± 44.72 | 0.0 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| Infiltration - Portscan | 73.52 ± 19.14 | 79.34 ± 20.32 | 99.86 ± 0.05 | 99.93 ± 0.03 |
| Portscan | 22.14 ± 43.35 | 74.24 ± 38.14 | 99.97 ± 0.02 | 99.97 ± 0.02 |
| SSH-Patator (unseen) | 0.01 ± 0.02 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| False-positive rate | 0.97 ± 0.11 | 0.96 ± 0.09 | 0.02 ± 0.01 | 0.01 ± 0.0 |

## 12. Findings
1. **Random Forest and neural network are stable** on known attacks (about 99 to 100%) and both fail on SSH-Patator (0%).
2. **Slow DoS is best detected by the auto-encoder** (Slowloris 82 ± 18%, Slowhttptest 79 ± 20%), where the Random Forest scores 0%. Variability is high.
3. **The anomaly detectors are unstable.** A result such as 20.0 ± 44.72 (auto-encoder, FTP-Patator) is what is expected if one seed out of five detects the attack and the other four do not. The same pattern may apply to the auto-encoder on Portscan and DDoS.
4. **Earlier single-seed results are optimistic**: the Isolation Forest's 77.67% on Portscan becomes 74.24 ± 38.14, and the neural network's recall on Slowloris, near 0% in one run, reaches 19.68 ± 25.63.
5. **No detector catches SSH-Patator.**

## 13. Limits and caution
- Only the split and the models vary; the sampled rows are fixed, so the true variability is probably larger.
- Validation data only. No separate final test set yet.
- Slowhttptest (214 rows) and Botnet (221 rows) are small classes.
- The causes of the instability of the anomaly detectors are not yet investigated.
- Thresholds target about 1% false alarms and are not tuned.

## 14. Next steps
1. Inspect per-seed values in `results_multi_seed.csv` and find why the anomaly detectors vary.
2. Test more training iterations and other thresholds, and compare variability.
3. Build the evaluator database (recall and false-positive rate per defender and attack).
4. Test whether the attack type can be recognised without the label.
5. Keep a final test set that is not used for any choice.
