from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.kavach3d.detector import SAMPLE_SCENARIOS, analyze_scam_risk
from src.kavach3d.economics import simulate_revenue_model


class TestKavach3D(unittest.TestCase):
    def test_detects_digital_arrest_and_phishing_urls(self) -> None:
        da = analyze_scam_risk(SAMPLE_SCENARIOS["digital_arrest"]["text"], channel="whatsapp_call")
        self.assertEqual(da["verdict"], "CRITICAL_SCAM")
        self.assertGreaterEqual(da["risk_score"], 60)

        phish = analyze_scam_risk(SAMPLE_SCENARIOS["kyc_phish"]["text"], channel="sms")
        self.assertEqual(phish["verdict"], "CRITICAL_SCAM")
        codes = [t["code"] for t in phish["triggers"]]
        self.assertIn("suspicious_url", codes)

    def test_safe_bank_alert_stays_low_risk(self) -> None:
        safe = analyze_scam_risk(SAMPLE_SCENARIOS["safe_alert"]["text"], channel="sms")
        self.assertEqual(safe["verdict"], "LOW_RISK_SAFE")
        self.assertLess(safe["risk_score"], 28)

    def test_revenue_model_produces_inr_profits(self) -> None:
        econ = simulate_revenue_model(family_subscribers=12000, merchant_shops=2500)
        self.assertGreater(econ["monthly_revenue_inr"], 0)
        self.assertGreater(econ["monthly_net_profit_inr"], 0)
        self.assertEqual(len(econ["six_month_projection"]), 6)


if __name__ == "__main__":
    unittest.main()
