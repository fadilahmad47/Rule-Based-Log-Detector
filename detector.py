#!/usr/bin/env python3
"""
Simplified Log Anomaly Detector
- Rule-based (regex thresholds) for SOC L1 triage.
- No ML; uses built-ins + pandas for parsing.
"""
import os
import argparse
import json
import re
import pandas as pd
from datetime import datetime
from collections import Counter

def load_rules(config_path):
    """Load regex rules from JSON."""
    with open(config_path, 'r') as f:
        return json.load(f)['anomaly_patterns']

def parse_logs(log_file):
    """Load logs as DataFrame, auto-assign headers if missing."""
    df = pd.read_csv(log_file)
    if df.columns.tolist() == [0, 1, 2, 3]:  # No headers detected
        df.columns = ['timestamp', 'level', 'message', 'ip']
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

def detect_anomalies(df, rules):
    """Apply regex rules with optional time-window spikes."""
    anomalies = []
    for rule in rules:
        pattern = re.compile(rule['regex'], re.IGNORECASE)
        # Broaden search: Combine level + message
        df_search = df['message'].fillna('') + ' ' + df['level'].fillna('')
        df['match'] = df_search.str.contains(pattern, na=False)
        
        if 'window_minutes' in rule:
            # Spike detection: Group by time window
            window_size = f"{rule['window_minutes']}min"  # e.g., '5T' = 5min bins
            df['window'] = df['timestamp'].dt.floor(window_size)
            spike_counts = df[df['match']].groupby('window').size()
            max_spike = spike_counts.max()
            if max_spike >= rule['threshold']:
                peak_window = spike_counts.idxmax()
                # Matches in peak window only
                peak_matches = df[(df['match']) & (df['window'] == peak_window)]['message'].tolist()[:5]
                anomalies.append({
                    'type': f"{rule['name']}_spike",
                    'count': max_spike,
                    'matches': peak_matches,
                    'timestamp': peak_window.strftime('%Y-%m-%d %H:%M:%S')
                })
        else:
            # Total fallback (for non-window rules)
            count = df['match'].sum()
            if count >= rule['threshold']:
                anomalies.append({
                    'type': rule['name'],
                    'count': count,
                    'matches': df[df['match']]['message'].tolist()[:5],
                    'timestamp': df['timestamp'].min().strftime('%Y-%m-%d %H:%M:%S')
                })
    return anomalies

def main():
    parser = argparse.ArgumentParser(description="Simple Log Anomaly Detector")
    parser.add_argument("log_file", help="Path to log CSV")
    parser.add_argument("--config", default="rules.json", help="Rules config")
    parser.add_argument("--output", help="Export anomalies to CSV (optional)")
    parser.add_argument("--baseline", action="store_true", help="Update/create baseline instead of detecting")
    args = parser.parse_args()
    
    rules = load_rules(args.config)
    df = parse_logs(args.log_file)
    
    BASELINE_FILE = 'baseline.json'

    # === BASELINE MODE ===
    if args.baseline:
        baseline = {}
        for rule in rules:
            pattern = re.compile(rule['regex'], re.IGNORECASE)
            df_search = df['message'].fillna('') + ' ' + df['level'].fillna('')
            count = len(df[df_search.str.contains(pattern, na=False)])
            baseline[rule['name']] = count
        with open(BASELINE_FILE, 'w') as f:
            json.dump(baseline, f, indent=4)
        print(f"Baseline updated: {baseline}")
        return  # ← THIS return MUST be indented inside main() and inside the if block
    
    # === NORMAL DETECTION MODE ===
    anomalies = detect_anomalies(df, rules)
    
    if anomalies:
        print("Anomalies detected:")
        for a in anomalies:
            print(f"- {a['type']}: {a['count']} hits since {a['timestamp']}")
            for msg in a['matches']:
                print(f"  Ex: {msg}")
    else:
        print("No anomalies found.")
    
    # Export block
    if args.output and anomalies:
        export_data = []
        for a in anomalies:
            export_data.append({
                'type': a['type'],
                'count': a['count'],
                'first_seen': a['timestamp'],
                'examples': '; '.join(a['matches'])
            })
        pd.DataFrame(export_data).to_csv(args.output, index=False)
        print(f"Anomalies exported to {args.output}")
    elif args.output:
        print("No anomalies to export.")
    
    # === BASELINE DRIFT COMPARISON ===
    drifts = []
    if os.path.exists(BASELINE_FILE):
        with open(BASELINE_FILE, 'r') as f:
            baseline = json.load(f)
        for a in anomalies:
            base_name = a['type'].replace('_spike', '')
            b_count = baseline.get(base_name, 0)
            if a['count'] > 2 * b_count:
                drifts.append(f"Drift alert: {a['type']} ({a['count']} vs baseline {b_count} - 2x higher!)")
    
    if drifts:
        print("\nBaseline Drifts:")
        for d in drifts:
            print(d)

if __name__ == "__main__":
    main()