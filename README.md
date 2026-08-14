# OpenRTB 2.5 Mock Auction Engine & Diagnostic API

A lightweight, high-performance mock programmatic ad-serving auction engine built with **Python**, **FastAPI**, and **Pydantic**. This service simulates real-time bidding (RTB) mechanics, OpenRTB 2.5 protocol parsing, and partner integration diagnostics.

## Key Features
* **OpenRTB 2.5 Protocol Compliance**: Schema validation for impressions, device parameters, and banner creative specifications.
* **Second-Price Auction Engine**: Simulates multiple DSP bidders with dynamic second-price clearing logic.
* **Diagnostic Telemetry & RCA**: Captures integration errors (e.g., malformed payloads, missing dimension parameters) and provides structured Root Cause Analysis (RCA) and resolution recommendations.
* **Automated Unit Testing**: Complete test coverage using `pytest` and `httpx`.

## Tech Stack
* **Language**: Python 3.14.7
* **Framework**: FastAPI, Uvicorn
* **Data Validation**: Pydantic v2
* **Testing**: Pytest, HTTPX

---

## Getting Started

### 1. Setup Virtual Environment
```bash
python -m venv venv

# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# macOS/Linux:
source venv/bin/activate
