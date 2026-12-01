import platform
import subprocess
import socket
import psutil

def ping_host(host="8.8.8.8"):
    flag = "-n" if platform.system() == "Windows" else "-c"
    try:
        r = subprocess.run(["ping", flag, "2", host],
                           capture_output=True, text=True, timeout=8)
        return {"host": host, "status": "Online" if r.returncode == 0 else "Unreachable",
                "details": r.stdout[-500:]}
    except Exception as e:
        return {"host": host, "status": "Error", "details": str(e)}

def dns_lookup(domain):
    try:
        ips = sorted({x[4][0] for x in socket.getaddrinfo(domain, None)})
        return {"domain": domain, "status": "Success", "ips": ips}
    except Exception as e:
        return {"domain": domain, "status": "Failed", "ips": [], "details": str(e)}

def get_network_interfaces():
    result = []
    for name, addresses in psutil.net_if_addrs().items():
        for a in addresses:
            if a.family == socket.AF_INET:
                result.append({"Interface": name, "IP": a.address, "Netmask": a.netmask})
    return result

def get_default_gateway():
    try:
        r = subprocess.run(["ipconfig"], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if "Default Gateway" in line:
                value = line.split(":", 1)[-1].strip()
                if value:
                    return value
        return "Not detected"
    except Exception as e:
        return str(e)

def flush_dns_cache():
    import subprocess
    try:
        result = subprocess.run(
            ["ipconfig", "/flushdns"],
            capture_output=True,
            text=True,
            timeout=15
        )
        return {
            "success": result.returncode == 0,
            "message": result.stdout.strip() or result.stderr.strip()
        }
    except Exception as e:
        return {"success": False, "message": str(e)}
