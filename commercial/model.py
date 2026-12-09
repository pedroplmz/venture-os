"""Run python3 -B commercial/model.py at the repository root. Standard library only."""
import csv
import math
from pathlib import Path

RATE = 30  # USD per founder hour, assumed replacement cost
print("|Offer/case|New/mo|Active M12|MRR M12|Sales Y1|Cash contribution Y1|Founder hours Y1|Economic operating profit Y1|CAC incl time|GM incl service|Break-even accounts|")
print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
with Path(__file__).with_name("assumptions.csv").open() as source:
    for row in csv.DictReader(source):
        offer, case = row.pop("offer"), row.pop("case")
        a = {key: float(value) for key, value in row.items()}
        price = a["price_usd"]
        adds = a["qualified_month"] * a["conversion"]
        service = a["service_hours_per_active"]
        fixed_hours = a["sales_hours_month"] + a["admin_hours_month"]
        active = months = 0
        for month in range(12):
            active = active * (1 - a["churn"]) + adds
            months += active
        cash_unit = price * .97 - a["inference_per_active"] - a["hosting_per_active"]
        gross_unit = cash_unit - RATE * service
        contribution = cash_unit * months
        hours = fixed_hours * 12 + service * months
        profit = contribution - 12 * a["fixed_cash_month"] - RATE * hours
        be = math.ceil((a["fixed_cash_month"] + RATE * fixed_hours) / gross_unit) if gross_unit > 0 else "never"
        cac = RATE * a["sales_hours_month"] / adds if adds else math.inf
        print(f"|{offer}/{case}|{adds:.2f}|{active:.2f}|{active*price:,.0f}|{months*price:,.0f}|{contribution:,.0f}|{hours:.1f}|{profit:,.0f}|{cac:.0f}|{gross_unit/price:.0%}|{be}|")
