# Clinic Payback Model

A spreadsheet decision model for a service business with limited appointment capacity. It links demand, staffing, acquisition and visit economics to two different questions: when operations turn profitable and when the original investment is recovered.

![Four modeled payback scenarios: base P20, fifth clinician P20, +3% average order value and -3% materials cost P18, +5% and -5% P17](assets/payback-scenarios.svg)

## Open and try

1. Download [Clinic-Payback-Model.xlsx](workbooks/Clinic-Payback-Model.xlsx), upload it to your Drive and open it as a native Google Sheet (**File > Save as Google Sheets**). The workbook includes its source tabs and runs without a private Drive link or database.
2. On the first tab, choose an alternative in **F2** and switch **F3** between monthly profit and cumulative balance. The main chart shows historical periods 1-12, then baseline and one selected scenario through period 24.
3. On the scenarios tab, change planned workdays, the regular and overtime limits, or the price and materials assumptions. The dashboard also estimates whether an advertising test could fit unused regular slots and cover its cost on first visits.

## What the workbook shows

- Request and appointment-level data, reconstructed monthly financials, pivots, formulas and live charts.
- Paid and referral acquisition, first-visit conversion, cost per paid first visit and 40-working-day return rates on mature cohorts.
- A capacity-constrained forecast. The baseline uses recent weighted visit economics rather than assuming a seasonal pattern. The control case retains the original static unit economics for comparison.

In the smoothed forecast, the baseline recovers investment in P20. A 3% higher average check and 3% lower materials cost bring that to P18; the 5%/5% scenario brings it to P17. The source inputs are a synthetic training dataset. These are scenario results, not estimates of impact for a real clinic.

The five unchanged [CSV snapshots](data/) are included for reproducibility and inspection. The workbook is the runnable model; the CSV files do not contain its formulas or charts. See the [data dictionary and checks](docs/data-dictionary.md).

## Presentation

- [Six-slide case summary (PDF)](presentation/Clinic-Payback-LinkedIn-Final.pdf)
- [Watch the 40-second walkthrough on YouTube](https://www.youtube.com/shorts/6bHKXe0uEJA) or [download the original MP4](presentation/Clinic-Payback-Motion.mp4). Silent, using the same synthetic case data.
- [LinkedIn-style preview (HTML)](presentation/Clinic-Payback-Feed-Preview-Final.html). Download and open in a browser to switch between mobile and desktop views.
