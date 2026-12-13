from __future__ import annotations


def simulate_revenue_model(
    family_subscribers: int = 12000,
    family_price_inr: float = 99.0,
    merchant_shops: int = 2500,
    merchant_price_inr: float = 149.0,
    b2b_api_calls_month: int = 2500000,
    api_price_per_call_inr: float = 0.08,
    monthly_infra_cost_inr: float = 180000.0,
    monthly_growth_pct: float = 18.0,
) -> dict:
    """Models Indian B2C Family Shield + Kirana UPI Merchant + Fintech API profits in INR."""
    b2c_rev = family_subscribers * family_price_inr
    merchant_rev = merchant_shops * merchant_price_inr
    b2b_rev = b2b_api_calls_month * api_price_per_call_inr
    gross_mrr = b2c_rev + merchant_rev + b2b_rev

    support_and_ops = (family_subscribers * 6.0) + (merchant_shops * 14.0) + (b2b_api_calls_month * 0.012)
    total_cost = monthly_infra_cost_inr + support_and_ops
    net_profit = gross_mrr - total_cost
    margin_pct = (net_profit / gross_mrr) * 100.0 if gross_mrr > 0 else 0.0

    projections = []
    factor = 1.0 + (monthly_growth_pct / 100.0)
    cur_rev = gross_mrr
    cur_var = support_and_ops
    for idx in range(1, 7):
        profit = cur_rev - (monthly_infra_cost_inr + cur_var)
        projections.append({
            "month": f"M{idx}",
            "mrr_inr": round(cur_rev),
            "net_profit_inr": round(profit),
        })
        cur_rev *= factor
        cur_var *= (1.0 + (monthly_growth_pct * 0.65) / 100.0)

    return {
        "currency": "INR",
        "b2c_revenue_inr": round(b2c_rev),
        "merchant_revenue_inr": round(merchant_rev),
        "b2b_api_revenue_inr": round(b2b_rev),
        "monthly_revenue_inr": round(gross_mrr),
        "monthly_net_profit_inr": round(net_profit),
        "annualized_arr_inr": round(gross_mrr * 12),
        "net_margin_pct": round(margin_pct, 1),
        "six_month_projection": projections,
    }
