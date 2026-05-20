import requests
import json
import logging

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3" # or mistral

def generate_threat_narrative(attacker_id, events):
    """
    Attempts to generate a threat narrative using Ollama.
    Falls back to a deterministic heuristic if Ollama is unreachable.
    """
    
    # Analyze events to build context
    if not events:
        return "No malicious events detected for this entity."

    attack_types = set([str(e.get("PredictedLabel")) for e in events if e.get("PredictedLabel") not in ("BENIGN", None)])
    phases = set([str(e.get("KillChainPhase")) for e in events if e.get("KillChainPhase") not in ("None", None)])
    
    start_time = events[0].get("Timestamp")
    end_time = events[-1].get("Timestamp")
    
    prompt = f"""
You are a Senior SOC Analyst. Write a 3-sentence threat intelligence summary for the following activity:
Attacker Identity: {attacker_id}
Start Time: {start_time}
End Time: {end_time}
Detected Attacks: {', '.join(attack_types)}
Kill Chain Phases: {', '.join(phases)}

Keep it highly professional, analytical, and focused on timeline reconstruction.
"""
    
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }, timeout=3.0)
        
        if response.status_code == 200:
            return response.json().get("response", "").strip()
    except Exception as e:
        logging.warning(f"Ollama AI backend unavailable. Using heuristic fallback. Error: {e}")
        pass

    # Heuristic Fallback Engine
    return _generate_heuristic_fallback(attacker_id, attack_types, phases, start_time)

def _generate_heuristic_fallback(attacker_id, attack_types, phases, start_time):
    if not attack_types:
        return f"Behavioral analysis of {attacker_id} indicates normal network patterns with no significant Kill Chain escalation."
    
    types_str = " and ".join(attack_types)
    phases_str = ", ".join(phases)
    
    narrative = f"Entity {attacker_id} exhibited suspicious activity beginning at {start_time}, characterized primarily by {types_str}. "
    narrative += f"This behavior maps directly to the following Kill Chain phases: {phases_str}. "
    
    if "DDoS" in attack_types:
        narrative += "The presence of Denial of Service activity suggests a deliberate attempt to disrupt network availability, warranting immediate mitigation."
    elif "BruteForce" in attack_types:
        narrative += "Credential access attempts indicate a targeted effort to compromise authentication mechanisms."
    elif "PortScan" in attack_types:
        narrative += "Active scanning behavior points to early-stage reconnaissance, likely preceding a more aggressive exploit attempt."
        
    return narrative

def generate_mitigation_suggestions(attack_types):
    """
    Returns mitigation suggestions based on attack types.
    """
    suggestions = []
    if "DDoS" in attack_types:
        suggestions.append("Deploy rate limiting and enable anti-DDoS scrubbing on edge routers.")
    if "BruteForce" in attack_types:
        suggestions.append("Enforce Account Lockout policies and mandate Multi-Factor Authentication (MFA).")
    if "PortScan" in attack_types:
        suggestions.append("Update firewall rules to block aggressive scanners and restrict external access to critical ports.")
        
    if not suggestions:
        suggestions.append("Continue monitoring traffic baselines for anomalies.")
        
    return suggestions

def chat_with_analyst(query, context):
    """
    Simulates a chat with an AI SOC analyst.
    """
    prompt = f"Context: {context}\nUser Question: {query}\nAs a SOC Analyst, answer the question clearly and professionally."
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }, timeout=2.0)
        if response.status_code == 200:
            return response.json().get("response", "").strip()
    except:
        pass
    
    # Fallback Chat Heuristics
    q = query.lower()
    if "why" in q and "ddos" in q:
        return "The ML engine classified this as DDoS because it detected a massive spike in flow volume and packets/second targeting specific endpoints, consistent with a saturation attack."
    elif "before" in q and "impact" in q:
        return "Before the impact phase, the attacker typically engaged in Reconnaissance (PortScan) to map open services, followed by Credential Access (BruteForce) to gain initial footholds."
    elif "dangerous" in q:
        return "Based on the severity mapping, DDoS is flagged as Critical due to its immediate threat to network availability, while BruteForce is High due to potential unauthorized access."
    elif "path" in q or "explain" in q:
        return "The attack path usually begins with external scanning, moves to targeted authentication attacks against discovered services, and escalates to service disruption if credentials aren't acquired."
    else:
        return "I am operating in fallback mode. The network traffic indicates multiple Kill Chain phases ranging from Reconnaissance to Impact. Please refer to the Timeline and Heatmap for visual correlations."

def generate_report_markdown(attacker_id, events, narrative, mitigations):
    """
    Generates a markdown formatted threat report.
    """
    if not events: return "No data."
    start_time = events[0].get("Timestamp")
    end_time = events[-1].get("Timestamp")
    
    report = f"# CYBER THREAT INCIDENT REPORT\n"
    report += f"**Subject Identity:** `{attacker_id}`\n"
    report += f"**Time Window:** `{start_time}` to `{end_time}`\n\n"
    
    report += f"## 1. Executive Summary\n"
    report += f"{narrative}\n\n"
    
    report += f"## 2. Kill Chain Progression\n"
    for e in events:
        report += f"- **[{e.get('Timestamp')}]** {e.get('PredictedLabel')} ({e.get('KillChainPhase')})\n"
        
    report += f"\n## 3. Recommended Mitigations\n"
    for m in mitigations:
        report += f"- {m}\n"
        
    return report

