|Offer/case|New/mo|Active M12|MRR M12|Sales Y1|Cash contribution Y1|Founder hours Y1|Economic operating profit Y1|CAC incl time|GM incl service|Break-even accounts|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Pix/down|0.40|2.29|160|1,333|1,255|134.1|-3,008|375|8%|45|
|Pix/base|1.80|15.72|1,572|11,368|10,800|221.7|3,909|100|65%|5|
|Pix/up|4.00|40.82|5,307|36,416|34,763|338.1|24,261|68|80%|5|
|Fin/down|0.16|0.81|141|1,224|1,145|160.0|-4,074|1312|25%|9|
|Fin/base|0.72|5.69|1,423|10,638|10,106|229.1|2,813|333|71%|3|
|Fin/up|2.16|20.91|7,320|51,125|48,861|423.1|35,568|167|83%|2|
|Agency/down|0.20|1.01|101|874|813|134.2|-3,514|900|3%|99|
|Agency/base|0.80|6.02|903|6,866|6,477|214.4|-255|300|58%|5|
|Agency/up|2.40|22.06|4,964|35,282|33,596|356.2|22,431|125|79%|3|

## Recompute and interpret

From the repo root run `python3 -B commercial/model.py`. Edit commercial/assumptions.csv for all offer-specific inputs. All figures are hypothetical USD, pre-tax, unlevered. Use a planning translation of R$5 per USD for Pix only (not a spot quote). Pix prices of R$350/500/650 per batch imply $70/100/130. A subscription here means one separately agreed paid batch each month. The model assumes qualified-account-to-recurring conversion directly. Pilot-only revenue is excluded. A pilot at R$500 counts toward MRR only after renewal.

Start at zero. New accounts = qualified accounts/month × close rate. Prior active × (1 − monthly churn) + new = month-end active, charged a full month. Fractional accounts are expected values. Revenue = price × sum of active months. Cash contribution deducts assumed 3% payment fees and per-account inference and hosting. Gross margin also charges service/support time at $30/hour. Economic operating profit deducts fixed cash plus delivery, selling and admin hours once. Founder compensation is imputed, cash operating surplus before owner pay = contribution less 12 × fixed cash. Cash acquisition budget $0 across all cases. Time-inclusive CAC = monthly sales hours × $30 / new accounts. Monthly break-even = ceiling((fixed cash + fixed hours × $30) / gross profit per account). These are prospective business costs only. No cost incurred for this test. Taxes, working capital, setup costs and hiring are excluded. Unavailable hours, long sales cycles or partial first months reduce feasibility.

## Paths at base price

Each cell gives whole active accounts needed and monthly qualified accounts needed to reach the target by month 12 from zero, at base conversion and churn. Required monthly qualified = ceiling(target accounts × churn / ((1 − (1 − churn)^12) × conversion)). Expanding the funnel would also increase selling hours and CAC may rise.

|Offer|$1k MRR|$5k MRR|$10k MRR|Practical constraint at $10k|
|---|---:|---:|---:|---|
|Pix|10 / 8|50 / 39|100 / 77|100 delivery hours/month before sales. Partner distribution and faster matching required.|
|Fin|4 / 5|20 / 22|40 / 43|80 delivery hours/month. Standardize one intent and one outcome export.|
|Agency|7 / 10|34 / 46|67 / 90|121 delivery hours/month. Agencies must aggregate multiple clients or narrow the service.|
