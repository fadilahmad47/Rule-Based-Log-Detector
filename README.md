# Rule-Based Log Detector – No ML Needed

[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Blue Team Ready](https://img.shields.io/badge/blue%20team-ready-brightgreen)](#)
[![Stars](https://img.shields.io/github/stars/fadilahmad47/FIM-Tool?style=social)](https://github.com/fadilahmad47/FIM-Tool/stargazers)
[![Forks](https://img.shields.io/github/forks/fadilahmad47/FIM-Tool?style=social)](https://github.com/fadilahmad47/FIM-Tool/network/members)

A **lightweight, beginner-friendly log anomaly detector** tool

### Why This Project Rocks for Entry-Level Roles
- Spike alerts (e.g., 3+ failed logins in 5 minutes)
- Historical baseline + drift detection
- CSV export for incident reports
- Runs in seconds on any VM

### Features
- Regex + time-window spike detection
- Configurable rules in `rules.json`
- Baseline creation & drift alerts (`--baseline`)
- Structured CSV export (`--output`)
- Works on Apache, auth.log, or any CSV logs

### 30-Second Quick Start
```
git clone https://github.com/fadilahmad47/Rule-Based-Log-Detector.git
cd Rule-Based-Log-Detector
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run detection + export
python detector.py sample_logs.csv --config rules.json --output anomalies.csv
```
### Demo Output
```
Anomalies detected:
- failed_login_spike: 2 hits since 2025-11-20 10:00:00
  Ex: Failed password for user
  Ex: Failed password for invalid user
- error_spike_spike: 5 hits since 2025-11-20 10:00:00
  ...

Baseline Drifts:
Drift alert: error_spike_spike (5 vs baseline 0 - 2x higher!)
```
### :file_folder: File Structure
```
Rule-Based-Log-Detector/
├── detector.py              ← Main script
├── sample_logs.csv          ← Demo data
├── rules.json               ← Configurable rules
├── baseline.json            ← Auto-generated baseline
├── requirements.txt
└── README.md
```
## Contributing
Fork, PR, or issues welcome!  

## Author
**Fadil Ahmad**  
Cybersecurity Student • Blue-Team Builder • India  

**Connect**  
→ LinkedIn: [linkedin.com/in/fadilahmad47](https://linkedin.com/in/fadilahmad47)  


**Portfolio live & growing — star this repo if it helped you level up! ⭐**
