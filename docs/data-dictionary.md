# Inputs, calculations and verification

| CSV | Grain or role | Key fields |
| --- | --- | --- |
| [branding-2.3.csv](../data/branding-2.3.csv) | One generated client acquisition record | Period, client ID, promoter score, source and grouped source. The first five columns are the input fields; neighbouring sheet material is kept in the snapshot. |
| [needs-2.3.csv](../data/needs-2.3.csv) | Client x period with a recorded need | Period, client ID, generated name, age, brand indicator. |
| [requests-2.3.csv](../data/requests-2.3.csv) | Appointment request | Period, client ID, scheduled or missed. |
| [visits-2.3.csv](../data/visits-2.3.csv) | Completed visit | Period/workday, generated clinician and client ID, synthetic names, service price, materials cost, feedback, source, margin and a legacy repeat flag. |
| [report-2.3.csv](../data/report-2.3.csv) | Period x KPI matrix / reconciliation | First column is the KPI, following columns represent periods. This is a report snapshot, not an event table. |

## Analytical definitions

- Join acquisition, requests and visits by client ID, not name. Distinguish unique people from events. Paid cost per first visit uses recorded ad spend / unique paid-source clients who completed a first visit.
- The 40-working-day return rate uses clients with complete follow-up and a visit on a later day within that window. The common acquisition-period comparison controls the observation window but is not a causal estimate. Referral cost is not independently recorded.
- Capacity = clinicians x workdays x regular visits per clinician-day. Served demand is bounded by both demand and regular plus approved overtime capacity. Margin at the visit level excludes staffing and other fixed costs.
- The rolling forecast weights the prior three months by visits and gradually approaches that level from the last observed month. Planned workdays and cost assumptions can be varied. A single year does not establish seasonality.
- Monthly operating profit and cumulative investment recovery are separate outputs. The historical starting balance is carried into the forecast.

## Reproduction checks

In the converted workbook, keep the smoothed assumption. Confirm forecast payback periods P20, P18 and P17 for baseline, 3%/3% and 5%/5%. Then switch the scenario dropdown: the third chart series changes, while historical and baseline values stay in place. The channel sheet should show 1,205 paid-source first visits at an observed cost of about EUR 42.32. Some exploratory legacy chart types can change or drop in XLSX conversion; the three main dashboard charts are the supported view.
