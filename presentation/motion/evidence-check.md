# Clinic Payback: evidence check for the motion brief

**Status, 2026-12-14:** the published six-page PDF and six HTML sections agree on the numeric claims used here. Both were checked against the XLSX/CSV package at [524c7049](https://github.com/aleck77/clinic-payback-model/tree/524c7049c4cd28982f287f9becb364c1df3e334d). The underlying materials are synthetic. No source was changed or re-exported. [Machine-readable claims](claims.json) · [Storyboard](storyboard.md).

| Slide | Check | Result and locator |
|---|---|---|
| 1 | P15 baseline demand and unit economics | 565.2758 requests, 480 regular slots; €236.95 AOV and €81.94 materials per visit. `Сценарии · расчёт!C25:H25,N25,V25`. |
| 2 | Capacity and hiring | Four clinicians leave about 85/130 requests unmet in P15/P16; five leave 0/about 10, with about 35 slots unused in P15. 600−480 = 120 additional regular slots, and hiring minus baseline is −€3,256.90 cumulative at P15. `Сценарии · расчёт!E25:M26,E73:M74`. The P24 comparison is about +€17.0k for hiring, so no categorical claim that hiring is bad. |
| 3 | Channels and repeat visits | Joined the three source CSVs by client ID, grouped by acquisition period P2–P6, and counted any request and an observed first visit. Paid: 1,068/907/789; referral: 343/269/223. Converted visit dates with `(period−1)×20+day`; final observed day 239; first visit ≤199 required a full 40-working-day window. Return: 126/727 = 17.3%, 52/181 = 28.7%. All observed periods: recorded €51,000 / 1,205 paid first visits = €42.32. Budget source `Recover_REPORT!B25:M25`; workbook check `Каналы · расчёт!AD2:AI2,H2:I3239`. |
| 4 | Payback vs operating break-even | P12 cumulative start −€70,558. First nonnegative cumulative period: base P20; +3% AOV/−3% materials P18; +5%/−5% P17; hire P20. Workbook-only +5% AOV/control also P17 in smoothing mode, but is not a carousel chart series. `Сценарии · расчёт!B12,H16:H20,O3:T14`. |
| 5 | Two clinician examples | Independently grouped P12 visits by clinician ID in source CSV. 113 visits each for the displayed examples. Aggregate prices / materials: €28,859/€10,753 (AOV €255.39, materials €95.16, after materials €160.23) vs €25,196/€7,991 (€222.97, €70.72, €152.26). No procedure-mix adjustment or causal effect. |
| 6 | Decision rule | `Клиника · дашборд!A14:C22` tests an illustrative paid budget conditional on available ordinary slots. Do not frame the rule as proof that paid acquisition never pays or referrals are free. |

## Independent forecast reconciliation

Recomputed five scenarios in Python using the workbook's saved demand path and input assumptions, not its stored profit or cumulative values. Applied regular + eligible overtime capacity, booked visits capped at demand, varying AOV/materials, wages, incremental overhead, and the cumulative roll-forward from P12. Results matched all **300** capacity, served/unserved, profit and cumulative comparisons across 60 scenario-period rows; maximum absolute discrepancy was below 0.00015 (saved-cell precision). This does **not** certify recalculation in native Excel/Google Sheets or independently validate the demand forecast.

| Scenario | Before crossing | First nonnegative balance |
|---|---:|---:|
| Base | P19 −€6,728.36 | P20 +€2,340.89 |
| AOV +3% / materials −3% | P17 −€1,208.85 | P18 +€12,311.95 |
| AOV +5% / materials −5% | P16 −€2,061.68 | P17 +€14,415.81 |
| AOV +5% only, workbook control | P16 −€10,135.34 | P17 +€4,375.31 |
| Fifth clinician | P19 −€1,135.59 | P20 +€10,200.97 |

## Guardrails before rendering

- Label €3.3k as a cumulative difference versus baseline at P15, not the price of hiring.
- Keep acquisition cohorts, eligible repeat-visit denominators and all-period paid cost visibly distinct.
- For the chart, show full historical P1–P12 once. Draw forecast from the P12 junction, mark the division, and use actual model points. Do not invent seasonality or demand reactions.
- Treat the P17 scenario as sensitivity. The featured decision is the +3%/−3% scenario; none of the outcomes is observed impact.
- Slide 5 after-materials balance is not profit or fully loaded contribution. Keep the labels unambiguous in the video.
