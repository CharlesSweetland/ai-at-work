Here's the bottom-up sizing. Before you put it in the deck, one thing matters more than the rest: **with your two inputs, the market comes out small for a seed round.** If every invoice from every formal SME in Nigeria were financed, gross revenue would be about NGN 65bn a year (about $43m). The year-5 base case is about NGN 300m (about $200k). The biggest lever is the NGN 12m average invoice book, which is roughly $8k a year per SME. Check whether that figure is a median or a mean, and whether it covers each SME's whole invoice book, before the deck goes out.

===DELIVERABLE===

# Market sizing: invoice financing for Nigerian SMEs
*Bottom-up, prepared for the seed deck. Every assumption carries an ID (A1, A2…) and is either sourced or marked **TBV** (to be validated).*

## Headline numbers

| | Definition | Invoice value | Gross revenue pool | USD (A12) |
|---|---|---|---|---|
| **TAM** | Every invoice issued by formal SMEs in Nigeria | NGN 1.35tn | **NGN 64.9bn** | $43m |
| **SAM** | Invoices we can finance in the launch cities by year 5 (Lagos, Abuja, Port Harcourt) | NGN 258bn | **NGN 12.4bn** | $8.3m |
| **SOM** | Our year-5 volume (base case) | NGN 6.2bn financed | **NGN 298m** | $198k |

Gross revenue here means fees charged to SMEs, before our cost of funds and before losses.

## Rollout (our assumption)
- **Years 1–3:** Lagos only.
- **Year 4:** Abuja and Port Harcourt.
- **Year 5:** consolidate the three cities. Other cities are left out of SAM.

## Assumptions register

| ID | Assumption | Value | Status | How to validate |
|---|---|---|---|---|
| A1 | SMEs in Lagos that issue formal invoices | 41,000 | **Sourced**: internal data team estimate | Put the method in the appendix. Cross-check against the SMEDAN/NBS national MSME survey and the CAC company register. |
| A2 | Average annual invoice book per Lagos SME | NGN 12m | **Sourced**: internal data team estimate | Confirm it's a mean, not a median. The sizing needs the mean. Test it against invoice data from pilot customers. |
| A3 | Lagos share of Nigeria's invoice-issuing SMEs | 30% | **TBV** | Regional split in the SMEDAN/NBS survey or the CAC register |
| A4 | Average book outside Lagos, relative to Lagos | 75% (NGN 9m) | **TBV** | Same sources; regional turnover data |
| A5 | Abuja and Port Harcourt share of national SMEs | 20% | **TBV** | Same sources |
| A6 | Share of invoices issued on credit terms | 70% | **TBV** | Customer discovery interviews; pilot invoice data |
| A7 | Share of credit invoices owed by creditworthy buyers (corporates, multinationals, solvent government bodies) | 50% | **TBV** | Pilot debtor mix; underwriting policy |
| A8 | Eligible share of invoice value (A6 × A7) | 35% | Derived from A6 and A7 | |
| A9 | Pricing: monthly rate × amount advanced × average tenor | 3.0% × 80% × 2 months = **4.8% of invoice value** | **TBV** | Competitor price lists; commercial lending rates; willingness-to-pay interviews |
| A10 | Year-5 penetration of SMEs in each city | Lagos 5%; Abuja/Port Harcourt 2% | **TBV** | Comparable fintech adoption curves; planned CAC and sales capacity |
| A11 | Share of eligible invoices an active customer actually finances | 60% | **TBV** | Pilot repeat-usage data |
| A12 | Exchange rate | NGN 1,500 = $1 | **TBV**: illustrative only | Use the CBN/NFEM rate on the deck date |

## Calculations

**TAM**
- National invoice-issuing SMEs: 41,000 ÷ 30% = 136,700 (A1, A3)
- Lagos: 41,000 × NGN 12m = NGN 492bn
- Outside Lagos: 95,700 × NGN 9m = NGN 861bn (A4)
- Total invoice value: **NGN 1,353bn**
- × 4.8% (A9) = **NGN 64.9bn**

**SAM**
- Abuja and Port Harcourt: 20% × 136,700 = 27,300 SMEs × NGN 9m = NGN 246bn (A5)
- Launch cities in total: 492 + 246 = NGN 738bn
- × 35% eligible (A8) = NGN 258bn
- × 4.8% = **NGN 12.4bn**

**SOM (year 5, base case)**
- Lagos: 2,050 active SMEs × (12m × 35% × 60%) = 2,050 × NGN 2.52m = NGN 5.17bn financed
- Abuja and Port Harcourt: 547 active SMEs × (9m × 35% × 60%) = 547 × NGN 1.89m = NGN 1.03bn financed
- Total financed: NGN 6.20bn
- × 4.8% = **NGN 298m**

## Sensitivity (year-5 SOM)

| Case | Eligible share | Utilisation | Take rate | Penetration (Lagos / other cities) | Financed | Revenue |
|---|---|---|---|---|---|---|
| Low | 25% | 50% | 3.5% | 3% / 1% | NGN 2.2bn | **NGN 75m** ($50k) |
| Base | 35% | 60% | 4.8% | 5% / 2% | NGN 6.2bn | **NGN 298m** ($198k) |
| High | 45% | 70% | 6.0% | 10% / 4% | NGN 18.6bn | **NGN 1.1bn** ($744k) |

**What moves the answer most.** A2 (average book) and A10 (penetration) each scale SOM in direct proportion. A9 (pricing) comes next. A3 changes TAM but not SOM.

## Implications investors will ask about
- **Revenue per customer is low.** A base-case Lagos customer generates about NGN 121k a year in gross fees (about $81). CAC and servicing costs have to sit well below that, which points to a low-touch, digital or partner-led acquisition model.
- **Capital needed.** Financing NGN 6.2bn a year at an 80% advance and a 60-day tenor keeps about NGN 0.8bn (about $540k) of lending capital outstanding. This needs a debt or warehouse facility as well as equity.
- **Gross is not net.** The revenue pool is before cost of funds and defaults. Net revenue could be well under half of the gross figure at current Nigerian lending rates (TBV).

## Suggested slide wording
> **NGN 1.35tn** of formal SME invoices a year in Nigeria. **NGN 258bn** of them are financeable in our three launch cities. We start with 41,000 invoicing SMEs in Lagos.

===END===

**What I'd do before this goes in the deck**

1. **Re-check A2 first.** If the true mean invoice book is closer to NGN 50m, every figure above roughly quadruples. That's the difference between a hard story and a good one. Ask the data team whether NGN 12m is a mean or a median, and whether it covers the whole book.
2. **Get A6, A7 and A11 from your pilot**, if you have one. Real invoice and debtor data from even 20 customers would turn three TBVs into evidence.
3. **Consider where the bigger pool might be.** If the numbers stay small, investors will ask about larger SMEs, anchor-buyer or supply-chain finance (a corporate's whole supplier base onboarded in one go), and other products such as payments or working-capital loans. Sizing those is out of scope here, but I can add them if you want.

Without browsing, I haven't looked up any external figures. That's why everything except your two internal numbers is marked TBV. I can do a sourcing pass on A3–A5, A9 and A12 next if you'd like.
