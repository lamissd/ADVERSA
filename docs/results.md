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

## 7. Next step
Test anomaly detectors (auto-encoder and Isolation Forest) trained on normal traffic only.

_Results: pending._
