# NetOpsX – Network Monitoring & Incident Management System

## Overview
NetOpsX is a Python-based network monitoring prototype designed to monitor connectivity, identify common network issues, diagnose failures, and maintain incident records through an interactive dashboard.

## Key Features
- Ping-based connectivity monitoring
- DNS resolution checks
- Default gateway detection
- HTTPS connectivity testing
- Network health dashboard with visual analytics
- Automated diagnosis of common connectivity issues
- SQLite-based incident tracking
- CSV incident data export
- PDF incident report generation
- DNS cache flushing
- Network interface information

## Technology Stack
Python | Streamlit | SQLite | Pandas | Plotly | ReportLab

## Installation

1. Clone the repository:
   `git clone https://github.com/ragavi1930-k/NetOpsX.git`

2. Navigate to the project:
   `cd NetOpsX`

3. Install dependencies:
   `pip install -r requirements.txt`

4. Run the application:
   `python -m streamlit run app/main.py`

## Project Scope
This project is a local network monitoring prototype. Monitoring results depend on the host system and network environment. DNS cache flushing may require administrator privileges.

## Author
Ragavi K

## Dashboard Screenshots

### Main Dashboard
![Main Dashboard](dashboard.png)

### Incident Management
![Incident Management](incident-management.png)
