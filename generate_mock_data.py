import json
import random
import csv
from datetime import datetime, timedelta

def generate_mock_data():
    base_time = datetime(2023, 11, 1, 10, 0, 0)
    
    # Attack IPs
    attackers = [
        "192.168.1.15",
        "10.0.0.52",
        "172.16.4.110"
    ]
    
    targets = [
        "192.168.1.100", # Web Server
        "192.168.1.101"  # DB Server
    ]
    
    attack_types = ["BENIGN", "DDoS", "BruteForce", "PortScan"]
    
    # Generate Timeline Data
    timeline_data = []
    all_events = []
    
    for attacker in attackers:
        events = []
        # Recon phase (PortScan)
        time_offset = random.randint(0, 3600)
        timestamp = base_time + timedelta(seconds=time_offset)
        for port in [22, 80, 443, 3306, 8080]:
            event = {
                "Timestamp": (timestamp + timedelta(seconds=random.randint(1, 10))).strftime("%Y-%m-%d %H:%M:%S"),
                "Dst IP": targets[0],
                "Dst Port": port,
                "PredictedLabel": "PortScan",
                "KillChainPhase": "Reconnaissance"
            }
            events.append(event)
            all_events.append({"Src IP": attacker, **event})
            
        # Credential Access (BruteForce)
        timestamp += timedelta(minutes=15)
        for i in range(20):
            event = {
                "Timestamp": (timestamp + timedelta(seconds=i*2)).strftime("%Y-%m-%d %H:%M:%S"),
                "Dst IP": targets[0],
                "Dst Port": 22,
                "PredictedLabel": "BruteForce",
                "KillChainPhase": "Credential Access"
            }
            events.append(event)
            all_events.append({"Src IP": attacker, **event})
            
        # Impact (DDoS)
        timestamp += timedelta(minutes=30)
        for i in range(50):
            event = {
                "Timestamp": (timestamp + timedelta(seconds=random.random())).strftime("%Y-%m-%d %H:%M:%S"),
                "Dst IP": targets[0],
                "Dst Port": 80,
                "PredictedLabel": "DDoS",
                "KillChainPhase": "Impact"
            }
            events.append(event)
            all_events.append({"Src IP": attacker, **event})
            
        # Mix some benign
        timestamp += timedelta(minutes=60)
        for i in range(10):
            event = {
                "Timestamp": (timestamp + timedelta(minutes=i*5)).strftime("%Y-%m-%d %H:%M:%S"),
                "Dst IP": targets[0],
                "Dst Port": random.choice([80, 443]),
                "PredictedLabel": "BENIGN",
                "KillChainPhase": "None"
            }
            events.append(event)
            all_events.append({"Src IP": attacker, **event})

        timeline_data.append({
            "Attacker_IP": attacker,
            "Attack_Events": events
        })

    # Add general benign traffic
    for i in range(200):
        event = {
            "Src IP": f"192.168.1.{random.randint(20, 50)}",
            "Timestamp": (base_time + timedelta(minutes=random.randint(0, 120))).strftime("%Y-%m-%d %H:%M:%S"),
            "Dst IP": targets[0],
            "Dst Port": random.choice([80, 443]),
            "PredictedLabel": "BENIGN",
            "KillChainPhase": "None"
        }
        all_events.append(event)

    # Sort all events
    all_events.sort(key=lambda x: x["Timestamp"])
    
    # Save Timeline JSON
    with open("ag_trafik_projesi/outputs/attack_timeline.json", "w", encoding="utf-8") as f:
        json.dump(timeline_data, f, indent=2)

    with open("ag_trafik_projesi/outputs/mock_predictions.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["Src IP", "Timestamp", "Dst IP", "Dst Port", "PredictedLabel", "KillChainPhase"])
        writer.writeheader()
        writer.writerows(all_events)

    # Save Metrics
    metrics = {
        "RandomForest": {"Accuracy": 0.985, "Precision": 0.982, "Recall": 0.988, "F1": 0.985},
        "XGBoost": {"Accuracy": 0.991, "Precision": 0.990, "Recall": 0.992, "F1": 0.991},
        "LightGBM": {"Accuracy": 0.993, "Precision": 0.992, "Recall": 0.994, "F1": 0.993}
    }
    with open("ag_trafik_projesi/outputs/model_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    print("Mock data generated successfully in ag_trafik_projesi/outputs/")

if __name__ == "__main__":
    generate_mock_data()
