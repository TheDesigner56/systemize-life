"""
Systemize Life — Family Operating System
Google Sheets dashboard builder and data layer.
"""

import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# We'll import gspread after OAuth is set up
# For now, build the data structures and sheet layout


SHEET_TABS = {
    "Earnings Tracker": {
        "headers": [
            "Date", "Person", "Source", "Gross Amount (£)",
            "Tax Reserved (%)", "Tax Reserved (£)", "Net (£)", "Notes"
        ],
        "description": "Monthly income tracking for Gid and Courtney. Auto-calculates tax reserves."
    },
    "Debt Dashboard": {
        "headers": [
            "Debt Name", "Type", "Lender", "Current Balance (£)",
            "APR (%)", "Min Payment (£)", "Actual Payment (£)",
            "0% Expiry Date", "Credit Limit (£)", "Priority Rank",
            "Snowball Order", "Avalanche Order", "Notes"
        ],
        "description": "All debts with snowball/avalanche payoff strategy."
    },
    "Insurance Register": {
        "headers": [
            "Policy Type", "Provider", "Policy Number", "Covered Parties",
            "Premium (£)", "Payment Frequency", "Renewal Date",
            "Cover Level", "Excess (£)", "Claims Submitted", "Claim Status", "Notes"
        ],
        "description": "All insurance policies — health, dental, life, pet, car, home."
    },
    "Tax & Investments": {
        "headers": [
            "Tax Year", "Estimated Tax Bill (£)", "Payment on Account 1 (£)",
            "Payment on Account 2 (£)", "Due Date POA1", "Due Date POA2",
            "ISA Allowance (£20000)", "ISA Used (£)", "LISA Contributions (£)",
            "LISA Bonus (£)", "Premium Bonds (£)", "Pension Contributions (£)", "Notes"
        ],
        "description": "Tax planning and investment tracking. ISA allowance resets April 6."
    },
    "Life Admin Calendar": {
        "headers": [
            "Category", "Item", "Due Date", "Recurrence",
            "Status", "Assigned To", "Notes"
        ],
        "description": "Shared calendar — kids, dog, car, house, all recurring life admin."
    },
    "Net Worth Summary": {
        "headers": [
            "Month", "Year", "Total Assets (£)", "Total Liabilities (£)",
            "Net Worth (£)", "Monthly Change (£)", "Monthly Change (%)", "Notes"
        ],
        "description": "Monthly net worth snapshots. Pulls from other tabs where possible."
    }
}

# Known insurance policies from sir's brief
INSURANCE_POLICIES = [
    {
        "policy_type": "Dental",
        "provider": "Company Scheme (Gid)",
        "policy_number": "TBD",
        "covered_parties": "Gid",
        "premium": 0,
        "payment_frequency": "Monthly (via employer)",
        "renewal_date": "TBD",
        "cover_level": "Highest",
        "excess": "TBD",
        "claims_submitted": 0,
        "claim_status": "",
        "notes": "Company-provided, highest dental cover tier"
    },
    {
        "policy_type": "Health",
        "provider": "Company Scheme (Gid)",
        "policy_number": "TBD",
        "covered_parties": "Gid",
        "premium": 0,
        "payment_frequency": "Monthly (via employer)",
        "renewal_date": "TBD",
        "cover_level": "Highest plan",
        "excess": "TBD",
        "claims_submitted": 0,
        "claim_status": "",
        "notes": "Company-provided, highest health cover tier"
    },
    {
        "policy_type": "Life",
        "provider": "Vitality",
        "policy_number": "TBD",
        "covered_parties": "Gid, Courtney",
        "premium": 0,
        "payment_frequency": "Monthly",
        "renewal_date": "TBD",
        "cover_level": "TBD",
        "excess": "N/A",
        "claims_submitted": 0,
        "claim_status": "",
        "notes": "Vitality life insurance — joint or two separate policies?"
    },
    {
        "policy_type": "Pet",
        "provider": "LVPET",
        "policy_number": "TBD",
        "covered_parties": "Loki (dog)",
        "premium": 0,
        "payment_frequency": "Monthly/Annual",
        "renewal_date": "TBD",
        "cover_level": "TBD",
        "excess": "TBD",
        "claims_submitted": 1,
        "claim_status": "Pending — ~£400 for disease treatment",
        "notes": "Claim by end of year. ~£400 paid out of pocket. Need to submit documentation."
    },
    {
        "policy_type": "Car",
        "provider": "TBD",
        "policy_number": "TBD",
        "covered_parties": "Gid, Courtney",
        "premium": 0,
        "payment_frequency": "TBD",
        "renewal_date": "TBD",
        "cover_level": "TBD",
        "excess": "TBD",
        "claims_submitted": 0,
        "claim_status": "",
        "notes": "Car insurance — need details"
    },
]

# Life admin items from sir's brief
LIFE_ADMIN_ITEMS = [
    {
        "category": "Kids",
        "item": "Woodcomb Junior School Application",
        "due_date": "2026-09-01",
        "recurrence": "Once (window: Sept–Jan)",
        "status": "Not Started",
        "assigned_to": "Gid/Courtney",
        "notes": "Application window September–January. Laker starts Sept 2027. Drops nursery cost."
    },
    {
        "category": "Kids",
        "item": "Nursery Payment Drop (Laker)",
        "due_date": "2027-09-01",
        "recurrence": "Once",
        "status": "Noted",
        "assigned_to": "System",
        "notes": "Laker moves from nursery to school — monthly nursery cost drops."
    },
    {
        "category": "Kids",
        "item": "Second Child School Research",
        "due_date": "TBD",
        "recurrence": "Once",
        "status": "Not Started",
        "assigned_to": "Gid/Courtney",
        "notes": "When does second child start school? Same or different school?"
    },
    {
        "category": "Dog (Loki)",
        "item": "Vaccination — Annual Booster",
        "due_date": "TBD",
        "recurrence": "Annual",
        "status": "Need Date",
        "assigned_to": "Courtney/Gid",
        "notes": "Check vet records for last booster date"
    },
    {
        "category": "Dog (Loki)",
        "item": "Flea Treatment",
        "due_date": "TBD",
        "recurrence": "Monthly",
        "status": "Need Schedule",
        "assigned_to": "Courtney/Gid",
        "notes": "Monthly application — need to set recurring reminder"
    },
    {
        "category": "Dog (Loki)",
        "item": "Dewormer",
        "due_date": "TBD",
        "recurrence": "Quarterly",
        "status": "Need Schedule",
        "assigned_to": "Courtney/Gid",
        "notes": "Quarterly — usually paired with or offset from flea treatment"
    },
    {
        "category": "Dog (Loki)",
        "item": "LVPET Insurance Claim Follow-up",
        "due_date": "2026-05-19",
        "recurrence": "Weekly check",
        "status": "In Progress",
        "assigned_to": "JARVIS",
        "notes": "~£400 claim for disease treatment. Submit documentation, check weekly."
    },
    {
        "category": "Car",
        "item": "MOT",
        "due_date": "TBD",
        "recurrence": "Annual",
        "status": "Need Date",
        "assigned_to": "Gid",
        "notes": "Check current MOT expiry. Remind 6 weeks before."
    },
    {
        "category": "Car",
        "item": "Service",
        "due_date": "TBD",
        "recurrence": "Annual or mileage-based",
        "status": "Need Schedule",
        "assigned_to": "Gid",
        "notes": "Full service schedule — check manufacturer recommendations"
    },
    {
        "category": "Car",
        "item": "Insurance Renewal",
        "due_date": "TBD",
        "recurrence": "Annual",
        "status": "Need Date",
        "assigned_to": "Gid",
        "notes": "Shop around 4 weeks before renewal. Check comparison sites."
    },
    {
        "category": "House",
        "item": "Home Insurance Renewal",
        "due_date": "TBD",
        "recurrence": "Annual",
        "status": "Need Date",
        "assigned_to": "Gid/Courtney",
        "notes": "Buildings + contents? Check policy details."
    },
]


class Debt:
    """Represents a single debt with all tracking fields."""

    def __init__(
        self,
        name: str,
        debt_type: str,
        lender: str,
        balance: float,
        apr: float,
        min_payment: float,
        actual_payment: Optional[float] = None,
        zero_pct_expiry: Optional[str] = None,
        credit_limit: Optional[float] = None,
        priority: int = 0,
        notes: str = "",
    ):
        self.name = name
        self.debt_type = debt_type
        self.lender = lender
        self.balance = balance
        self.apr = apr
        self.min_payment = min_payment
        self.actual_payment = actual_payment or min_payment
        self.zero_pct_expiry = zero_pct_expiry
        self.credit_limit = credit_limit
        self.priority = priority
        self.notes = notes

    @property
    def monthly_interest(self) -> float:
        return (self.balance * (self.apr / 100)) / 12

    @property
    def is_zero_pct(self) -> bool:
        return self.apr == 0

    @property
    def days_until_expiry(self) -> Optional[int]:
        if not self.zero_pct_expiry:
            return None
        expiry = datetime.strptime(self.zero_pct_expiry, "%Y-%m-%d")
        return (expiry - datetime.now()).days

    @property
    def expiry_warning(self) -> bool:
        """True if 0% rate expires within 30 days."""
        days = self.days_until_expiry
        return days is not None and days <= 30

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.debt_type,
            "lender": self.lender,
            "balance": self.balance,
            "apr": self.apr,
            "min_payment": self.min_payment,
            "actual_payment": self.actual_payment,
            "zero_pct_expiry": self.zero_pct_expiry or "",
            "credit_limit": self.credit_limit or "",
            "priority": self.priority,
            "snowball_order": 0,
            "avalanche_order": 0,
            "notes": self.notes,
        }


class DebtPortfolio:
    """Collection of all debts with snowball and avalanche calculators."""

    def __init__(self, debts: list[Debt], monthly_free_cash: float = 0):
        self.debts = debts
        self.monthly_free_cash = monthly_free_cash

    @property
    def total_debt(self) -> float:
        return sum(d.balance for d in self.debts)

    @property
    def weighted_apr(self) -> float:
        if self.total_debt == 0:
            return 0
        return sum(d.balance * d.apr for d in self.debts) / self.total_debt

    @property
    def total_min_payments(self) -> float:
        return sum(d.min_payment for d in self.debts)

    @property
    def total_monthly_interest(self) -> float:
        return sum(d.monthly_interest for d in self.debts)

    @property
    def zero_pct_expiring_soon(self) -> list[Debt]:
        return [d for d in self.debts if d.expiry_warning]

    def snowball_order(self) -> list[Debt]:
        """Snowball: smallest balance first (psychological wins)."""
        return sorted(self.debts, key=lambda d: d.balance)

    def avalanche_order(self) -> list[Debt]:
        """Avalanche: highest APR first (mathematical optimum)."""
        return sorted(self.debts, key=lambda d: d.apr, reverse=True)

    def payoff_projection(self, method: str = "avalanche") -> list[dict]:
        """
        Simulate month-by-month payoff using extra cash beyond minimums.
        Returns list of monthly states.
        """
        debts = [Debt(
            name=d.name, debt_type=d.debt_type, lender=d.lender,
            balance=d.balance, apr=d.apr, min_payment=d.min_payment,
            actual_payment=d.actual_payment, zero_pct_expiry=d.zero_pct_expiry,
            credit_limit=d.credit_limit, priority=d.priority, notes=d.notes
        ) for d in self.debts]

        if method == "snowball":
            payoff_order = sorted(range(len(debts)), key=lambda i: debts[i].balance)
        else:
            payoff_order = sorted(range(len(debts)), key=lambda i: debts[i].apr, reverse=True)

        extra_cash = max(0, self.monthly_free_cash - self.total_min_payments)
        projection = []
        month = 0
        max_months = 360  # 30 years max

        while any(d.balance > 0 for d in debts) and month < max_months:
            month += 1
            month_data = {
                "month": month,
                "debts": [],
                "total_balance": 0,
                "total_interest": 0,
                "extra_applied": extra_cash,
            }

            for d in debts:
                if d.balance <= 0:
                    month_data["debts"].append({"name": d.name, "balance": 0, "paid_off": True})
                    continue

                interest = (d.balance * (d.apr / 100)) / 12
                payment = d.min_payment

                # Apply extra cash to highest priority active debt
                active_idx = next(
                    (idx for idx in payoff_order if debts[idx].balance > 0), None
                )
                if active_idx is not None and debts.index(d) == active_idx:
                    payment += extra_cash

                principal_payment = min(payment - interest, d.balance)
                d.balance -= principal_payment
                d.balance = max(0, d.balance)

                month_data["debts"].append({
                    "name": d.name,
                    "balance": round(d.balance, 2),
                    "interest_paid": round(interest, 2),
                    "principal_paid": round(principal_payment, 2),
                    "paid_off": d.balance <= 0,
                })
                month_data["total_balance"] += d.balance
                month_data["total_interest"] += interest

            month_data["total_balance"] = round(month_data["total_balance"], 2)
            month_data["total_interest"] = round(month_data["total_interest"], 2)
            projection.append(month_data)

        return projection

    def payoff_summary(self) -> dict:
        """Generate a readable summary comparing both methods."""
        snowball_proj = self.payoff_projection("snowball")
        avalanche_proj = self.payoff_projection("avalanche")

        snowball_months = len(snowball_proj) if snowball_proj else 0
        avalanche_months = len(avalanche_proj) if avalanche_proj else 0

        snowball_interest = round(
            sum(m["total_interest"] for m in snowball_proj), 2
        )
        avalanche_interest = round(
            sum(m["total_interest"] for m in avalanche_proj), 2
        )

        return {
            "total_debt": self.total_debt,
            "weighted_apr": round(self.weighted_apr, 2),
            "total_min_payments": self.total_min_payments,
            "total_monthly_interest": round(self.total_monthly_interest, 2),
            "monthly_free_cash": self.monthly_free_cash,
            "extra_per_month": max(0, self.monthly_free_cash - self.total_min_payments),
            "snowball": {
                "months_to_freedom": snowball_months,
                "years": round(snowball_months / 12, 1),
                "total_interest": snowball_interest,
                "freedom_date": (
                    (datetime.now() + timedelta(days=snowball_months * 30)).strftime("%B %Y")
                    if snowball_months else "N/A"
                ),
            },
            "avalanche": {
                "months_to_freedom": avalanche_months,
                "years": round(avalanche_months / 12, 1),
                "total_interest": avalanche_interest,
                "freedom_date": (
                    (datetime.now() + timedelta(days=avalanche_months * 30)).strftime("%B %Y")
                    if avalanche_months else "N/A"
                ),
                "savings_vs_snowball": round(snowball_interest - avalanche_interest, 2),
            },
            "zero_pct_warnings": [
                {
                    "name": d.name,
                    "expiry": d.zero_pct_expiry,
                    "days_left": d.days_until_expiry,
                    "balance": d.balance,
                }
                for d in self.zero_pct_expiring_soon
            ],
        }


# Example usage and test
if __name__ == "__main__":
    # Test with placeholder data
    sample_debts = [
        Debt("Car Loan", "Car", "TBD", 15000, 7.9, 350),
        Debt("Credit Card A", "Credit Card", "TBD", 4500, 0, 90, zero_pct_expiry="2026-08-01"),
        Debt("Credit Card B", "Credit Card", "TBD", 2800, 24.9, 70),
        Debt("Personal Loan", "Loan", "TBD", 8000, 12.5, 220),
    ]
    portfolio = DebtPortfolio(sample_debts, monthly_free_cash=2000)

    print("=== DEBT PORTFOLIO SUMMARY ===")
    summary = portfolio.payoff_summary()

    for k, v in summary.items():
        if k in ("snowball", "avalanche"):
            print(f"\n{k.upper()}:")
            for sk, sv in v.items():
                print(f"  {sk}: {sv}")
        elif k == "zero_pct_warnings":
            print(f"\n{k}:")
            for w in v:
                print(f"  {w}")
        else:
            print(f"{k}: {v}")

    print("\n=== SNOWBALL ORDER ===")
    for i, d in enumerate(portfolio.snowball_order(), 1):
        print(f"  {i}. {d.name}: £{d.balance:,.2f} @ {d.apr}%")

    print("\n=== AVALANCHE ORDER ===")
    for i, d in enumerate(portfolio.avalanche_order(), 1):
        print(f"  {i}. {d.name}: £{d.balance:,.2f} @ {d.apr}%")
