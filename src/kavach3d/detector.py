from __future__ import annotations

import json
import os
import re
from urllib.parse import parse_qs, urlparse
import urllib.error
import urllib.request

SCAM_PATTERNS = [
    (
        "digital_arrest_extortion",
        46,
        "Digital Arrest / Fake Police Impersonation",
        r"\b(digital\s*arrest|cbi|ncb|enforcement\s*directorate|trai\s*(?:disconnect|block)|fedex\s*parcel|customs\s*seized|money\s*laundering|skype\s*video\s*statement|stay\s*on\s*video)\b",
        "Indian police, CBI, or TRAI NEVER conduct arrests or ask for money over WhatsApp/Skype video calls. Hang up immediately.",
    ),
    (
        "upi_pin_or_collect_trap",
        42,
        "UPI PIN / Collect Request Trap",
        r"\b(enter\s*(?:your\s*)?upi\s*pin\s*(?:to\s*)?receive|accept\s*collect\s*request\s*to\s*get|scan\s*qr\s*to\s*receive|refund\s*upi\s*pin|cashback\s*pin)\b",
        "You NEVER need to enter your UPI PIN or approve a Collect request to RECEIVE money. Entering your PIN always debits money.",
    ),
    (
        "kyc_or_utility_scare",
        34,
        "Fake KYC / Bank / Electricity Cutoff Scare",
        r"\b(kyc\s*(?:expired|pending|update)|pan\s*card\s*blocked|electricity\s*(?:will\s*be\s*)?disconnected|power\s*cut\s*tonight|account\s*frozen|update\s*pan\s*immediately)\b",
        "Verify directly inside your official bank app or utility portal—never tap SMS links claiming tonight's cutoff.",
    ),
    (
        "task_or_investment_scam",
        36,
        "Fake Part-Time Task / Guaranteed Return Scam",
        r"\b(like\s*youtube\s*videos?\s*earn|work\s*from\s*home\s*₹?\d{3,5}\s*daily|telegram\s*task|prepaid\s*task|guaranteed\s*profit|double\s*your\s*money|apk\s*install)\b",
        "Legitimate jobs never ask you to send prepaid deposits on Telegram or install unknown .apk files.",
    ),
    (
        "secrecy_and_urgency",
        24,
        "Artificial Urgency & Secrecy Pressure",
        r"\b(within\s*(?:15|30|2)\s*(?:min|minutes|hours)|do\s*not\s*tell\s*anyone|don'?t\s*inform\s*family|urgent\s*action\s*required|last\s*warning|legal\s*action\s*in)\b",
        "Scammers force panic and isolation so you cannot verify with family or your bank.",
    ),
    (
        "apk_or_remote_access",
        38,
        "Screen-Share / APK Malware Risk",
        r"\b(anydesk|teamviewer|quicksupport|rustdesk|\.apk\b|download\s*support\s*app)\b",
        "Never install AnyDesk, QuickSupport, or .apk files sent by callers—they steal banking OTPs in real time.",
    ),
]

SUSPICIOUS_TLDS = {".xyz", ".top", ".tk", ".ml", ".ga", ".cf", ".click", ".buzz", ".icu", ".vip"}
OFFICIAL_HINTS = {"sbi", "hdfc", "icici", "axis", "paytm", "phonepe", "gpay", "npci", "uidai", "epfo", "irctc", "indiamart"}
TRUSTED_DOMAINS = {
    "onlinesbi.sbi", "sbi.co.in", "hdfcbank.com", "icicibank.com", "axisbank.com",
    "paytm.com", "phonepe.com", "npci.org.in", "uidai.gov.in", "cybercrime.gov.in",
}


def inspect_urls_and_upi(text: str) -> list[dict]:
    findings: list[dict] = []

    for upi_match in re.finditer(r"upi://pay\?[^\s]+", text, re.I):
        raw_upi = upi_match.group(0)
        parsed = urlparse(raw_upi)
        qs = parse_qs(parsed.query)
        pa = (qs.get("pa") or [""])[0]
        am = (qs.get("am") or [""])[0]
        findings.append({
            "type": "upi_intent",
            "target": raw_upi[:90],
            "risk_points": 28 if am else 16,
            "reason": f"Embedded UPI payment request to '{pa or 'unknown'}' (amount: ₹{am or 'open'}). Only approve if you are paying.",
        })

    for url_match in re.finditer(r"https?://[^\s<>'\"]+", text, re.I):
        raw_url = url_match.group(0).rstrip(".,);")
        parsed = urlparse(raw_url)
        host = (parsed.hostname or "").lower()
        if not host:
            continue

        if host in TRUSTED_DOMAINS or any(host.endswith("." + td) for td in TRUSTED_DOMAINS):
            continue

        pts = 0
        reasons: list[str] = []
        if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host):
            pts += 35
            reasons.append("raw IP address URL")
        if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
            pts += 28
            reasons.append("high-risk disposable domain TLD")
        if any(brand in host for brand in OFFICIAL_HINTS):
            pts += 34
            reasons.append("impersonates trusted Indian bank/gov brand")
        if host in {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy"}:
            pts += 18
            reasons.append("masked shortened URL hiding destination")

        if pts > 0:
            findings.append({
                "type": "suspicious_url",
                "target": raw_url[:90],
                "risk_points": pts,
                "reason": "; ".join(reasons).capitalize() + ".",
            })

    return findings


def _gemini_explain(text: str, verdict: str, api_key: str) -> str | None:
    prompt = (
        f"You are an Indian cybersecurity advisor. A user received this message/script (classified as {verdict}). "
        f"In 2 short plain-English sentences, explain the exact scam tactic and what the user should do.\n\n{text[:900]}"
    )
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 160},
    }).encode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        parts = data["candidates"][0]["content"]["parts"]
        out = "".join(p.get("text", "") for p in parts).strip()
        return out or None
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError):
        return None


def analyze_scam_risk(text: str, channel: str = "whatsapp") -> dict:
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Input text cannot be empty")

    triggers: list[dict] = []
    risk_score = 0

    for code, points, label, pattern, advice in SCAM_PATTERNS:
        if re.search(pattern, cleaned, re.I):
            risk_score += points
            triggers.append({
                "code": code,
                "label": label,
                "risk_points": points,
                "advice": advice,
            })

    link_findings = inspect_urls_and_upi(cleaned)
    for item in link_findings:
        risk_score += item["risk_points"]
        triggers.append({
            "code": item["type"],
            "label": f"Link/UPI Check: {item['target']}",
            "risk_points": item["risk_points"],
            "advice": item["reason"],
        })

    risk_score = max(0, min(100, risk_score))
    if risk_score >= 60:
        verdict = "CRITICAL_SCAM"
        action = "BLOCK & REPORT: Do not pay, share OTP, or stay on call. Dial 1930 or report at cybercrime.gov.in."
    elif risk_score >= 28:
        verdict = "SUSPICIOUS_CAUTION"
        action = "PAUSE & VERIFY: Independently confirm via your official bank/provider app before clicking or paying."
    else:
        verdict = "LOW_RISK_SAFE"
        action = "No major scam patterns detected—still never share OTPs or UPI PINs with anyone."

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    ai_summary = _gemini_explain(cleaned, verdict, api_key) if api_key else None
    mode = "gemini" if ai_summary else "local"
    if not ai_summary:
        if triggers:
            ai_summary = f"Detected {len(triggers)} fraud signal(s) on {channel}: {triggers[0]['advice']}"
        else:
            ai_summary = f"Analyzed {channel} input across 6 Indian fraud classes and URL/UPI rules with 0 threat matches."

    return {
        "channel": channel,
        "mode": mode,
        "risk_score": risk_score,
        "verdict": verdict,
        "recommended_action": action,
        "ai_summary": ai_summary,
        "triggers": triggers,
    }


SAMPLE_SCENARIOS = {
    "digital_arrest": {
        "channel": "whatsapp_call",
        "text": "URGENT CBI & TRAI Notice: Your Aadhaar & FedEx parcel with illegal items was seized for money laundering. You are under Digital Arrest. Stay on Skype video statement, do not tell anyone, and transfer ₹45,000 verification deposit within 30 minutes.",
    },
    "upi_collect": {
        "channel": "whatsapp",
        "text": "Congratulations! Your OLX furniture payment of ₹12,500 is ready. Accept this collect request or enter your UPI PIN to receive money now: upi://pay?pa=fastcash99@okicici&am=12500",
    },
    "kyc_phish": {
        "channel": "sms",
        "text": "Dear Customer, your SBI KYC expired today and PAN card will be blocked tonight. Update PAN immediately at http://sbi-kyc-verify-now.xyz/login within 15 minutes.",
    },
    "safe_alert": {
        "channel": "sms",
        "text": "Your A/c XX4821 is debited for INR 420.00 on 13-12-26 via UPI. If not done by you, visit https://onlinesbi.sbi or call official bank helpline.",
    },
}
