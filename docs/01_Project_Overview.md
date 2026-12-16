# 1. Project Overview

## 1.1 Identification
| Field | Value |
|---|---|
| Project | ADVERSA: Adaptive Multi-Agent Cybersecurity Simulation and Learning Framework |
| Type | Second-year engineering project, ENSI |
| Students | Lamiss Dachraoui, Yasmine Benkhalifa |
| Supervisor | Mme Mariem Bouchaala |
| Period | December 2026 to May 2027 |

## 1.2 Idea
Several defenders learn to detect the same set of attacks in different ways. An evaluator measures each defender on each attack type. A selector uses these results to choose the best defender for every attack.

## 1.3 Components
| Component | Role |
|---|---|
| Red agent 1 | Launches several attack types following fixed rules |
| Red agent 2 | Launches several attack types and learns which ones evade best |
| Blue agent 1 | Random Forest trained on all the selected attack types |
| Blue agent 2 | Neural network trained on all the selected attack types |
| Evaluator | Measures both defenders on each attack type |
| Database | Stores the results per defender and per attack type (SQLite) |
| Selector | Identifies the attack type and picks the best defender for it |

## 1.4 Attack types
Port scan, brute force, denial of service (DoS) and botnet. Web attacks may be added if time and data allow.

## 1.5 How it works
**Training**
1. Both blue agents are trained on the same training data.
2. The evaluator tests them on separate validation data, one attack type at a time.
3. It stores recall, false-positive rate, response time and score in the database.

**Simulation**
1. A red agent sends a group of network flows.
2. The selector predicts the attack type, without seeing the true label.
3. It reads the database and picks the best defender for that type.
4. That defender analyses the flows.
5. The evaluator measures the result on test data, which never changes the selector's database.

## 1.6 Data and limits
Attacks are rows of the CIC-IDS2017 dataset (corrected version) replayed in a simulation. No real system is targeted. Results apply only to the attack types tested.

## 1.7 Status
Design phase. Nothing has been implemented or tested yet.
