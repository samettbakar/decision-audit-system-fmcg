# Decision Audit System, grocery

**Was the extra stock needed?** I built a system that compares every order with what the store really needed, then follows what happened to the extra stock.

**[Open the live system](https://samettbakar.github.io/decision-audit-system-fmcg/)** (English and Turkish)

[![39,469 real grocery orders are checked twice. Was the extra stock needed? 67.1% of the extra units were still not needed 28 days later. What if it was cut? In a 3-month simulation, 3.4% less stock with profit intact, between −0.1% and +0.2%. The planner makes the final call.](assets/decision-audit-fmcg.svg)](https://samettbakar.github.io/decision-audit-system-fmcg/)

## Results
One supermarket, July to September 2019.

- **39,469** real orders checked, **5,148** above the calculated need.
- **67.1%** of the extra units still not needed four weeks after delivery (3,209 increases followed for 28 days).
- **16 days** of stock on hand when more was ordered, **6** needed (median).
- **531 of 562** measured cuts lost the store no money.
- **3.4% less stock, profit intact** when oversized orders are cut back (simulated, three months): average stock down 69,836, profit up 1,924 in local currency (+0.2%). If real costs are 10.7% below the record, profit slips by 2,539 (−0.1%).

## How it stays reliable
- Thresholds were set on January to June and locked before July to September was opened.
- The main figures and the profit change were computed with two separate programs.
- GitHub Actions compares every figure on the page with the recorded results before each release. If one differs, nothing is published.
- The page is read-only: no database, no form, no live AI call.

The reasons behind the increases are inferred from the data. The planner decides.

## Data
L. Zhao, L. Li and Z.-J. M. Shen (2020), [Transactional and in-store display data of a large supermarket for data-driven decision-making](https://doi.org/10.1002/nav.21957), Naval Research Logistics 67(8), 617–626. Only combined results are published here.

Samet Bakar, [LinkedIn](https://www.linkedin.com/in/sametbakar)
