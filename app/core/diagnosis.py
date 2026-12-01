def diagnose_network(ping_result, dns_result, gateway, https_connected=None):
    issues = []

    ping_status = ping_result.get("status", "Error")
    dns_status = dns_result.get("status", "Failed")

    if dns_status != "Success":
        issues.append("DNS resolution failed")

    if gateway == "Not detected" or not gateway:
        issues.append("Default gateway not detected")

    if ping_status != "Online":
        if https_connected is False:
            issues.append("External network connectivity failed")
        elif https_connected is True:
            issues.append("ICMP ping failed, but HTTPS connectivity is working")
        else:
            issues.append("Ping check failed; internet connectivity is not confirmed")

    if not issues:
        return {
            "status": "Healthy",
            "severity": "Low",
            "issues": ["No network issues detected"],
            "recommendation": "Network connectivity appears normal."
        }

    if https_connected is True and dns_status == "Success" and gateway:
        return {
            "status": "Healthy",
            "severity": "Low",
            "issues": issues,
            "recommendation": "Internet is reachable. ICMP ping may be blocked; monitor connectivity."
        }

    return {
        "status": "Fault Detected",
        "severity": "High",
        "issues": issues,
        "recommendation": "Check network adapter, gateway, internet connection and DNS settings."
    }
