# Kavach3D AI

[![Live 3D Website](https://img.shields.io/badge/Live%203D%20Demo-Open%20Website-22d3ee?style=for-the-badge)](https://naitik77-ai.github.io/kavach3d-ai/)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logoColor=white)
![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-10b981)
![3D Interactive UI](https://img.shields.io/badge/UI-60fps%203D%20Canvas-22d3ee)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)

> **Live 3D Demo:** **https://naitik77-ai.github.io/kavach3d-ai/**  
> Real-Time Indian Digital Arrest, Fake UPI, KYC Phishing & Voice-Scam Defense Studio with an Interactive 3D Threat Radar & INR Revenue Engine.

![Kavach3D AI Preview](docs/preview.svg)

## The Real-Life India Problem It Solves
Every busy working professional, parent, student, and shopkeeper in India deals with cyber-scams weekly—and existing tools are either reactive or ignore India-specific attack patterns:
- **"Digital Arrest" Video-Call Extortion:** Scammers impersonate CBI, TRAI, NCB, or FedEx over Skype/WhatsApp video calls demanding immediate transfers.
- **Fake UPI PIN / Collect Traps (`upi://pay?...`):** Fraudsters trick sellers on OLX/WhatsApp into entering their UPI PIN to "receive" money.
- **KYC / PAN / Electricity Disconnection SMS:** Lookalike links (`sbi-kyc-verify.xyz`), URL shorteners, and raw IP hosts steal OTPs.
- **AnyDesk / QuickSupport / `.apk` Malware:** Remote-access apps drain bank accounts in real time.

## Revenue & Profit Model (Built-In Interactive Simulator)
- **B2C Family Shield (`₹99/month`):** Protects up to 4 family members (especially parents/seniors) from scam links, calls, and UPI traps.
- **Kirana & Merchant Shield (`₹149/month`):** Protects small merchants from fake payment alerts and phishing links.
- **Fintech & Payment App API (`₹0.08/check`):** Real-time pre-transaction risk scoring endpoint (`POST /api/scan`).

## Features
- **Interactive 60fps 3D Threat Radar:** Drag-rotatable 3D wireframe shield sphere, dual gyroscope rings, and 3D particle starfield that shift dynamically between Emerald (Safe), Amber (Caution), and Crimson Threat Pulse (Critical Scam).
- **6 Indian Fraud Pattern Detectors + Link/UPI Inspector:** Flags Digital Arrest, UPI Collect traps, KYC scams, Telegram task scams, artificial urgency, remote-access apps, lookalike bank domains, and embedded `upi://` payloads.
- **Actionable Helpline Guidance:** Automatically surfaces India's National Cybercrime Helpline (`1930`) and `cybercrime.gov.in` steps when critical threats appear.
- **Zero-Dependency Setup + Optional Gemini AI:** Runs 100% locally out of the box, or set `GEMINI_API_KEY` in `.env` for LLM explanations.

---

## Visual Installation Guide

![Visual Setup Guide](docs/install-guide.svg)

### Option A: Download ZIP (Easiest — No Git Required)
1. Click the green **`<> Code`** button above → **`Download ZIP`**.
2. Extract the folder and open PowerShell / Terminal inside `kavach3d-ai`.
3. Start the 3D Web App:
   ```bash
   python -m src.kavach3d.cli serve
   ```
4. Open **`http://127.0.0.1:8070`** in Chrome, Brave, or Edge.

### Option B: Git Clone (Developers)
```bash
git clone https://github.com/Naitik77-ai/kavach3d-ai.git
cd kavach3d-ai
python -m src.kavach3d.cli serve
```

---

## CLI & Tests
```bash
# Scan a suspicious message from the terminal
python -m src.kavach3d.cli scan "URGENT CBI Digital Arrest: transfer 45000 in 30 minutes"

# Simulate INR revenue & profits
python -m src.kavach3d.cli economics --families 15000 --merchants 3000

# Run unit & live HTTP server integration tests
python -m unittest discover -s tests -v
```

## License
MIT — see [LICENSE](LICENSE).
