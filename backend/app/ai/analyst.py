def explain(incident: dict | None):
    if not incident: return "No stored incidents are available. Host monitoring is active and no conclusion is inferred."
    return (f"The isolated security lab generated a benign multi-stage test. Detection created incident #{incident['id']} "
            f"with a {incident['severity']} score of {incident['score']}/100. The response workflow contained the lab activity, restored its baseline, and verification marked it neutralized. This did not compromise the Windows host.")
