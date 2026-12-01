# NetOpsX - Intelligent Network Diagnosis & Recovery System
import socket
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.services.network_checker import (
    ping_host, dns_lookup, get_network_interfaces,
    get_default_gateway, flush_dns_cache
)
from app.core.diagnosis import diagnose_network
from app.core.incident_store import save_incident, get_incidents
from app.core.reporting import generate_pdf_report

st.set_page_config(
    page_title="NetOpsX | Network Operations Center",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
:root { color-scheme: dark; }
.stApp {
  background: radial-gradient(circle at 78% 0%, #102b43 0, transparent 34%),
              linear-gradient(145deg,#050b14,#091827 62%,#07111d);
  color: #e7f2fb;
}
.block-container {max-width: 1600px; padding-top: 1.4rem; padding-bottom: 2.5rem;}
[data-testid="stSidebar"] {
  background: linear-gradient(180deg,#0c1b2c,#07111d);
  border-right: 1px solid #1b4057;
}
h1,h2,h3 {color:#eaf7ff !important; letter-spacing:.3px;}
h1 {font-size:2.25rem !important; font-weight:800 !important;}
h2 {font-size:1.35rem !important;}
p, label, span {color:#d2e2ee;}
[data-testid="stMetric"] {
  background:linear-gradient(145deg,#10283d,#0a1928);
  border:1px solid #1c4b65; border-radius:14px;
  padding:15px 17px; box-shadow:0 8px 24px #0003;
}
[data-testid="stMetricLabel"] {color:#91aec2 !important;}
[data-testid="stMetricValue"] {color:#4de1d0 !important;font-weight:800;}
.stButton > button, .stDownloadButton > button {
  border:1px solid #28b9c8; border-radius:9px;
  background:linear-gradient(100deg,#087e9d,#12b9ad);
  color:#00151d; font-weight:800; min-height:42px;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color:#68f3e7; box-shadow:0 0 18px #00d9ff55;
}
div[data-testid="stDataFrame"], div[data-testid="stExpander"] {
  border:1px solid #1b4b63; border-radius:12px; overflow:hidden;
}
div[data-testid="stAlert"] {border-radius:10px;}
hr {border-color:#1c4055 !important;}
.section-kicker {
  color:#58d9e8; font-size:.78rem; font-weight:800;
  letter-spacing:2px; text-transform:uppercase; margin-bottom:.15rem;
}
.panel {
  background:linear-gradient(145deg,#0d2031,#0a1725);
  border:1px solid #1b4359; border-radius:14px;
  padding:16px 18px; margin-bottom:12px;
}
.muted {color:#8da9bc;font-size:.86rem;}
.good {color:#42dfb4;font-weight:800;}
.bad {color:#ff7887;font-weight:800;}
[data-testid="stCaptionContainer"] {color:#91aabd;}
</style>
""", unsafe_allow_html=True)

# Header
head_a, head_b = st.columns([3, 1])
with head_a:
    st.markdown("# 🌐 NetOpsX")
    st.markdown("**INTELLIGENT NETWORK DIAGNOSIS & RECOVERY SYSTEM**")
    st.caption("NETWORK OPERATIONS CENTER  /  LOCAL MONITORING PROTOTYPE")
with head_b:
    st.markdown("**SYSTEM TIME**")
    st.write(datetime.now().strftime("%d %b %Y  |  %H:%M:%S"))
    st.caption("Windows host monitoring")
st.divider()

# Control panel
st.sidebar.markdown("## 🎛️ CONTROL CENTER")
st.sidebar.caption("Configure and run a network diagnostic scan")
host = st.sidebar.text_input("Ping target", "8.8.8.8")
domain = st.sidebar.text_input("DNS / HTTPS domain", "google.com")
run_scan = st.sidebar.button("▶ RUN DIAGNOSTICS", type="primary", use_container_width=True)

if run_scan:
    with st.spinner("Checking reachability, DNS and gateway..."):
        ping = ping_host(host)
        dns = dns_lookup(domain)
        gateway = get_default_gateway()
        try:
            with socket.create_connection((domain, 443), timeout=5):
                https_connected = True
        except OSError:
            https_connected = False

        diagnosis = diagnose_network(ping, dns, gateway, https_connected)
        save_incident(
            diagnosis["status"], diagnosis["severity"],
            diagnosis["issues"], diagnosis["recommendation"]
        )
        st.session_state["results"] = {
            "ping": ping, "dns": dns, "gateway": gateway,
            "https_connected": https_connected, "diagnosis": diagnosis,
            "host": host, "domain": domain,
            "scanned_at": datetime.now().strftime("%d %b %Y %H:%M:%S"),
        }
    st.sidebar.success("Scan completed")

results = st.session_state.get("results")
incidents = get_incidents()
incident_df = pd.DataFrame(
    incidents,
    columns=["ID", "Timestamp", "Status", "Severity", "Issues", "Recommendation"]
) if incidents else pd.DataFrame(
    columns=["ID", "Timestamp", "Status", "Severity", "Issues", "Recommendation"]
)

# Top-level KPI strip
total = len(incident_df)
faults = int((incident_df["Status"] != "Healthy").sum()) if total else 0
healthy_scans = int((incident_df["Status"] == "Healthy").sum()) if total else 0
if results:
    ping_ok = results["ping"].get("status") == "Online"
    dns_ok = results["dns"].get("status") == "Success"
    gateway_ok = bool(results["gateway"]) and results["gateway"] != "Not detected"
    https_ok = bool(results.get("https_connected"))
    passed = sum([ping_ok, dns_ok, gateway_ok, https_ok])
    health = round(passed / 4 * 100)
    overall_label = "HEALTHY" if results["diagnosis"]["status"] == "Healthy" else "ATTENTION"
else:
    health, overall_label = 0, "NOT SCANNED"

st.markdown('<div class="section-kicker">Live operations overview</div>', unsafe_allow_html=True)
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("NETWORK HEALTH", f"{health}%" if results else "—", overall_label)
k2.metric("ACTIVE FAULT RECORDS", faults)
k3.metric("TOTAL SCANS", total)
k4.metric("HEALTHY SCANS", healthy_scans)
k5.metric("LATEST CHECK", results["scanned_at"].split()[-1] if results else "—")

st.markdown("---")
left, right = st.columns([1.65, 1], gap="large")

with left:
    st.markdown("### 🧭 Network topology")
    st.caption("Logical path from this host to external services; status reflects the latest scan.")
    if results:
        states = [
            ("LOCAL HOST", True),
            ("GATEWAY", gateway_ok),
            ("INTERNET / HTTPS", https_ok),
            ("DNS RESOLUTION", dns_ok),
        ]
    else:
        states = [
            ("LOCAL HOST", None), ("GATEWAY", None),
            ("INTERNET / HTTPS", None), ("DNS RESOLUTION", None)
        ]
    node_colors = [
        "#35d6b4" if state is True else "#ff7185" if state is False else "#47718b"
        for _, state in states
    ]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=[0, 1, 2, 3], y=[0, 0, 0, 0],
        mode="lines", line=dict(color="#24536b", width=5),
        hoverinfo="skip"
    ))
    fig.add_trace(go.Scatter(
        x=[0, 1, 2, 3], y=[0, 0, 0, 0],
        mode="markers+text",
        marker=dict(size=34, color=node_colors, line=dict(color="#d9f7ff", width=1.5)),
        text=[name for name, _ in states],
        textposition="bottom center",
        textfont=dict(color="#dcecf7", size=10),
        customdata=[
            "Detected" if state is True else "Failed" if state is False else "Awaiting scan"
            for _, state in states
        ],
        hovertemplate="%{text}<br>%{customdata}<extra></extra>",
    ))
    fig.update_layout(
        height=245, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font_color="#dcecf7",
        showlegend=False, margin=dict(l=15,r=15,t=20,b=65),
        xaxis=dict(visible=False, range=[-.35,3.35]),
        yaxis=dict(visible=False, range=[-.25,.55]),
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("### 📈 Incident trend")
    if total:
        trend = incident_df.copy()
        trend["Timestamp"] = pd.to_datetime(trend["Timestamp"], errors="coerce")
        trend = trend.dropna(subset=["Timestamp"]).sort_values("Timestamp").tail(30)
        trend["Result"] = trend["Status"].apply(
            lambda x: "Healthy" if x == "Healthy" else "Fault"
        )
        if not trend.empty:
            trend_chart = trend.groupby(
                [trend["Timestamp"].dt.strftime("%d %b %H:%M"), "Result"]
            ).size().unstack(fill_value=0)
            st.line_chart(trend_chart, use_container_width=True, height=220)
        else:
            st.info("No valid timestamps available for charting.")
    else:
        st.info("Run diagnostics to build incident trend analytics.")

with right:
    st.markdown("### 🚨 Alert & diagnosis feed")
    if results:
        diagnosis = results["diagnosis"]
        if diagnosis["status"] == "Healthy":
            st.success("NETWORK STATUS: HEALTHY")
        else:
            st.error("NETWORK STATUS: FAULT DETECTED")
        st.markdown(f"**Severity:** `{diagnosis['severity']}`")
        for issue in diagnosis["issues"]:
            st.markdown(f"- {issue}")
        st.info(diagnosis["recommendation"])
        st.caption(f"Last scan: {results['scanned_at']}")
    else:
        st.warning("No scan has been run in this session yet.")
    if results:
        st.markdown("#### Check results")
        checks_view = pd.DataFrame([
            ["ICMP ping", results["ping"].get("status", "Unknown")],
            ["DNS lookup", results["dns"].get("status", "Unknown")],
            ["Default gateway", "Detected" if gateway_ok else "Not detected"],
            ["HTTPS connection", "Connected" if https_ok else "Failed"],
        ], columns=["Check", "Result"])
        st.dataframe(checks_view, use_container_width=True, hide_index=True)
        with st.expander("Technical details"):
            st.write("**Ping output**")
            st.code(results["ping"].get("details", "No details"))
            st.write("**DNS addresses**")
            st.write(results["dns"].get("ips", []))
            st.write("**Gateway**")
            st.code(str(results["gateway"]))
    else:
        st.markdown('<div class="panel"><span class="muted">Run a scan to populate diagnostics, service status and technical details.</span></div>', unsafe_allow_html=True)

# Interfaces and recovery
st.markdown("---")
c1, c2 = st.columns([1.35, 1], gap="large")
with c1:
    st.markdown("### 🖧 Network interfaces")
    interfaces = get_network_interfaces()
    if interfaces:
        st.dataframe(pd.DataFrame(interfaces), use_container_width=True, hide_index=True)
    else:
        st.warning("No IPv4 network interfaces detected.")
with c2:
    st.markdown("### 🛠️ Recovery center")
    st.caption("Available action: clear the Windows DNS resolver cache.")
    if st.button("↻ FLUSH DNS CACHE", use_container_width=True):
        with st.spinner("Requesting DNS cache flush..."):
            recovery = flush_dns_cache()
        if recovery["success"]:
            st.success("DNS cache flush completed.")
        else:
            st.error("DNS cache flush could not be completed. Administrator permission may be required.")
        st.code(recovery["message"] or "No command output returned.")

# Incident history and exports
st.markdown("---")
st.markdown("### 📋 Incident management")
if total:
    st.dataframe(incident_df, use_container_width=True, hide_index=True)
    b1, b2, _ = st.columns([1, 1, 3])
    with b1:
        st.download_button(
            "⬇ Download CSV", incident_df.to_csv(index=False).encode("utf-8"),
            "NetOpsX_Incidents.csv", "text/csv", use_container_width=True
        )
    with b2:
        if st.button("Generate PDF report", use_container_width=True):
            try:
                report_path = generate_pdf_report(incidents)
                with open(report_path, "rb") as report_file:
                    st.download_button(
                        "⬇ Download PDF", report_file,
                        file_name="NetOpsX_Incident_Report.pdf",
                        mime="application/pdf", use_container_width=True
                    )
            except Exception as exc:
                st.error(f"PDF report generation failed: {exc}")
else:
    st.info("No incidents recorded yet. Run a diagnostic scan to populate the incident history.")

st.divider()
st.caption(
    "NetOpsX | Network monitoring • Fault diagnosis • Incident management • DNS recovery "
    "| Local monitoring prototype"
)
