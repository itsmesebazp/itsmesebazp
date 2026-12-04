#!/usr/bin/env python3
"""Financial model (founder salary EXCLUDED; add it as a fixed cost if the founder must draw pay)

Financial model for Opportunity 01 (Governed AI Academy, pivoted from DPCert).

Every input below is an ASSUMPTION unless tagged with a source ID from
21_SOURCE_REGISTER.md. Change inputs in SCENARIOS / COSTS, rerun:

    python3 tools/financial_model.py            # prints summary, writes data/financial_scenarios.csv

No demand figure here is evidence of demand. Replace with validation-sprint
results (19_LAUNCH_CHECKLIST.md, V-1..V-4) before committing launch capital.
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field
from pathlib import Path

MONTHS = 24

# ---------------------------------------------------------------- prices (ASSUMPTIONS)
PRICE = {
    "p1_practitioner": 695.0,   # individual list price, AI Governance Practitioner
    "p1_corp_seat": 465.0,      # blended corporate seat: owner-confirmed tiers 495 (5-9) / 445 (10-24) / 395 (25-49), 2026-12-04; mix ASSUMED
    "p2_literacy_seat": 36.0,   # per seat per year, min 50 seats
    "p3_aigp_prep": 349.0,      # independent AIGP readiness (exam fee NOT included; IAPP charges 649/799 [S30])
    "p4_42001_li": 1995.0,      # PECB 42001 Lead Implementer incl. exam (market ref EUR 2,795 / USD 1,998 [S34])
}
P4_PARTNER_COST_SHARE = 0.40    # UNVERIFIED share of P4 price paid to PECB for exam/courseware; confirm [S33]
PAYMENT_FEE = 0.032             # card processing + platform fee, blended ASSUMPTION
REFUND_RATE = 0.04
AI_TUTOR_COST_PER_LEARNER = 2.50  # LLM inference per active practitioner learner (ASSUMPTION)
LIVE_CLINIC_COST_PER_P1 = 25.0    # share of contract SME clinic time per P1 learner


@dataclass
class Scenario:
    name: str
    # monthly unit volumes at steady state (reached by ramp_months), ASSUMPTIONS
    p1_individual: float
    p1_corp_seats: float
    p2_literacy_seats_new: float   # new annual seats sold per month (billed upfront annually)
    p3_aigp: float
    p4_42001: float                # starts month 9 (after PECB partnership)
    ramp_months: int
    marketing_per_month: float
    renewal_rate_p2: float         # annual literacy seat renewal
    p4_start_month: int = 9
    p3_start_month: int = 4


SCENARIOS = [
    Scenario("conservative", p1_individual=3,  p1_corp_seats=4,  p2_literacy_seats_new=60,  p3_aigp=5,  p4_42001=1,
             ramp_months=15, marketing_per_month=3000, renewal_rate_p2=0.55),
    Scenario("realistic",    p1_individual=7,  p1_corp_seats=12, p2_literacy_seats_new=200, p3_aigp=12, p4_42001=3,
             ramp_months=12, marketing_per_month=4500, renewal_rate_p2=0.70),
    Scenario("aggressive",   p1_individual=15, p1_corp_seats=30, p2_literacy_seats_new=600, p3_aigp=25, p4_42001=8,
             ramp_months=10, marketing_per_month=8000, renewal_rate_p2=0.80),
]

# ---------------------------------------------------------------- costs (ASSUMPTIONS unless noted)
STARTUP = {
    "company_formation_and_registered_agent": 800,
    "legal_review_terms_claims_privacy": 6000,
    "trademark_search_and_filing_1_class": 1500,
    "professional_and_cyber_insurance_first_year_deposit": 1800,
    "sme_content_review_p1_p2_p3_120h_at_150": 18000,
    "instructional_design_and_video_production": 9000,
    "standards_and_reference_purchases_iso_42001_23894_etc": 900,
    "website_brand_landing_pages": 3500,
    "founder_aigp_exam_nonmember_[S30]": 799,
    "pecb_42001_trainer_qualification_course_and_exam": 2000,
    "validation_sprint_ads_and_tools": 4000,
    "contingency_10pct": 4800,
}

MONTHLY_FIXED = {
    "lms_and_course_hosting": 400,
    "crm_and_email_marketing": 250,
    "website_hosting_cdn_analytics": 80,
    "automation_platform": 100,
    "ai_tutor_and_support_agent_base": 150,
    "accounting_and_bookkeeping": 300,
    "insurance_monthly": 150,
    "regulatory_monitoring_sme_retainer_8h": 1200,
    "part_time_human_ops_and_sales_approval": 3000,
}
CORPORATE_SALES_COMMISSION = 0.10   # on P1 corp + P2

# LEAN profile (owner decision 2026-12-03): owner + AI do the work, all online, auto-graded,
# no paid expert reviewers, no live clinics, no sales commission. Cash items only.
STARTUP_LEAN = {
    "domain_name_1yr": 20,
    "company_formation_state_filing_typical": 100,   # varies by state (UNVERIFIED for owner's state)
}
MONTHLY_FIXED_LEAN = {
    "web_hosting_with_logins_and_database_free_tier": 0,  # e.g. free tiers; paid tier ~25/mo once usage grows
    "business_email": 0,                                   # existing Gmail
    "ai_tutor_api_usage": 20,
}


@dataclass
class MonthRow:
    month: int
    revenue: float = 0.0
    cogs: float = 0.0
    fixed: float = 0.0
    marketing: float = 0.0
    net: float = 0.0
    cumulative: float = 0.0
    learners: float = 0.0
    detail: dict = field(default_factory=dict)


def ramp(month: int, ramp_months: int) -> float:
    return min(1.0, month / ramp_months)


LEAN = False


def startup_costs() -> dict:
    return STARTUP_LEAN if LEAN else STARTUP


def monthly_fixed() -> dict:
    return MONTHLY_FIXED_LEAN if LEAN else MONTHLY_FIXED


def run(s: Scenario) -> list[MonthRow]:
    rows: list[MonthRow] = []
    cumulative = -sum(startup_costs().values())
    literacy_cohorts: dict[int, float] = {}
    for m in range(1, MONTHS + 1):
        r = ramp(m, s.ramp_months)
        p1i = s.p1_individual * r
        p1c = s.p1_corp_seats * r
        p2_new = s.p2_literacy_seats_new * r
        p3 = s.p3_aigp * r if m >= s.p3_start_month else 0.0
        p4 = s.p4_42001 * ramp(m - s.p4_start_month + 1, s.ramp_months) if m >= s.p4_start_month else 0.0
        literacy_cohorts[m] = p2_new
        p2_renew = literacy_cohorts.get(m - 12, 0.0) * s.renewal_rate_p2
        if m - 12 in literacy_cohorts:
            literacy_cohorts[m] += p2_renew  # renewed seats renew again next year

        rev = {
            "p1_individual": p1i * PRICE["p1_practitioner"],
            "p1_corporate": p1c * PRICE["p1_corp_seat"],
            "p2_literacy": (p2_new + p2_renew) * PRICE["p2_literacy_seat"],
            "p3_aigp": p3 * PRICE["p3_aigp_prep"],
            "p4_42001": p4 * PRICE["p4_42001_li"],
        }
        gross = sum(rev.values())
        net_rev = gross * (1 - REFUND_RATE)
        cogs = (
            gross * PAYMENT_FEE
            + rev["p4_42001"] * P4_PARTNER_COST_SHARE
            + (p1i + p1c + p3) * AI_TUTOR_COST_PER_LEARNER
            + (0 if LEAN else (p1i + p1c) * LIVE_CLINIC_COST_PER_P1)
            + (0 if LEAN else (rev["p1_corporate"] + rev["p2_literacy"]) * CORPORATE_SALES_COMMISSION)
            + p4 * 150.0  # trainer delivery cost per P4 learner (ASSUMPTION)
        )
        fixed = sum(monthly_fixed().values())
        mkt = 0 if LEAN else s.marketing_per_month
        net = net_rev - cogs - fixed - mkt
        cumulative += net
        rows.append(MonthRow(m, round(net_rev, 2), round(cogs, 2), fixed, mkt,
                             round(net, 2), round(cumulative, 2), round(p1i + p1c + p2_new + p2_renew + p3 + p4, 1),
                             {k: round(v, 2) for k, v in rev.items()}))
    return rows


def summarize(s: Scenario, rows: list[MonthRow]) -> dict:
    startup = sum(startup_costs().values())
    y1 = rows[:12]
    y2 = rows[12:24]
    rev_y1 = sum(r.revenue for r in y1)
    rev_y2 = sum(r.revenue for r in y2)
    cogs_y2 = sum(r.cogs for r in y2)
    fixed_y2 = sum(r.fixed + r.marketing for r in y2)
    first_positive = next((r.month for r in rows if r.net > 0), None)
    breakeven_cum = next((r.month for r in rows if r.cumulative >= 0), None)
    min_cash = min(min(r.cumulative for r in rows), -startup)
    # break-even P1-equivalent learners per month at steady state
    unit_contrib = PRICE["p1_corp_seat"] * (1 - REFUND_RATE - PAYMENT_FEE - CORPORATE_SALES_COMMISSION) \
        - AI_TUTOR_COST_PER_LEARNER - LIVE_CLINIC_COST_PER_P1
    be_units = math.ceil((sum(monthly_fixed().values()) + (0 if LEAN else s.marketing_per_month)) / unit_contrib)
    # CAC / LTV, corporate account (ASSUMPTIONS): 1 account = 4 P1 seats + 150 literacy seats
    acct_first_year = 4 * PRICE["p1_corp_seat"] + 150 * PRICE["p2_literacy_seat"]
    acct_contrib_margin = 0.72
    expected_years = 1 / (1 - s.renewal_rate_p2)
    ltv = acct_first_year * acct_contrib_margin * (0.6 + 0.4 * expected_years)  # P1 mostly one-off; literacy recurs
    accounts_per_month = s.p2_literacy_seats_new / 150
    cac = (0 if LEAN else s.marketing_per_month * 0.7 / max(accounts_per_month, 0.1) + 1500)  # lean: owner time, not cash
    return {
        "scenario": s.name,
        "startup_costs": round(startup),
        "revenue_y1": round(rev_y1),
        "revenue_y2": round(rev_y2),
        "monthly_revenue_m24": round(rows[-1].revenue),
        "gross_margin_y2_pct": round(100 * (rev_y2 - cogs_y2) / rev_y2, 1) if rev_y2 else 0,
        "contribution_after_marketing_y2_pct": round(100 * (rev_y2 - cogs_y2 - sum(r.marketing for r in y2)) / rev_y2, 1) if rev_y2 else 0,
        "profit_y1": round(sum(r.net for r in y1)),
        "profit_y2": round(sum(r.net for r in y2)),
        "first_profitable_month": first_positive,
        "cumulative_breakeven_month": breakeven_cum,
        "peak_cash_requirement": round(-min_cash),
        "breakeven_p1_corp_seat_equivalents_per_month": be_units,
        "corporate_account_cac": round(cac),
        "corporate_account_ltv": round(ltv),
        "ltv_to_cac": round(ltv / cac, 2) if cac else "n/a (no cash CAC)",
        "cac_payback_months": round(cac / (acct_first_year * acct_contrib_margin / 12), 1) if cac else 0,
    }


def main() -> None:
    global LEAN
    import sys
    LEAN = "--lean" in sys.argv
    out = Path(__file__).resolve().parent.parent / "data" / ("financial_scenarios_lean.csv" if LEAN else "financial_scenarios.csv")
    summaries = []
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "month", "net_revenue", "cogs", "fixed", "marketing", "net", "cumulative", "units"])
        for s in SCENARIOS:
            rows = run(s)
            for r in rows:
                w.writerow([s.name, r.month, r.revenue, r.cogs, r.fixed, r.marketing, r.net, r.cumulative, r.learners])
            summaries.append(summarize(s, rows))
    keys = list(summaries[0].keys())
    width = max(len(k) for k in keys)
    print(f"{'metric':<{width}}  " + "  ".join(f"{s['scenario']:>13}" for s in summaries))
    for k in keys[1:]:
        print(f"{k:<{width}}  " + "  ".join(f"{str(s[k]):>13}" for s in summaries))
    print(f"\nprofile: {'LEAN' if LEAN else 'STANDARD'}  monthly fixed: {sum(monthly_fixed().values())}  startup: {sum(startup_costs().values())}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
