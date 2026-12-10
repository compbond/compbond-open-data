# Flagship Paper A — Auto-Generated Econometric Tables (Phase-1 AEA/RAND Columnar Standard)

## T1

| **Panel A: Washington 2SHB 1534 Institutional Parameters & Sample Construction** | Statutory Rule / Statute | Pre-Jul 2024 Limit | Post-Jul 2024 Limit | 2024 Sample ($\pm 120$d) | Role in Identification |
|---|---|---:|---:|---:|---|
| General Construction Contractors | RCW 18.27 (2SHB 1534) | $12,000 | $30k (2.5×) | 7,906 sw. | Treated (above $10k credit cliff pre-law) |
| Specialty Construction Contractors | RCW 18.27 (2SHB 1534) | $6,000 | $15k (2.5×) | 2,604 sw. | Treated (crosses $10k credit cliff) |
| Electrical Contractors (Placebo) | RCW 19.28 (Unchanged) | $4,000 | $4k (1.0×) | 1,008 sw. | Untreated internal placebo control |
| Plumbing Contractors (Purged) | RCW 18.106 (SB 6170, Jul '23) | $6,000 | $6,000 | Confounded $+4.13^{***}$ pp | Purged (746 post vs. 0 pre 2023 echo) |
| Administrative Registries (Dec 2026) | License + Active Bond Files | 161,602 firms | 177,416 active bonds | 24,683 exit / 8,104 2-yr | Live bond audit: 166,500 A + 10,732 R; 0 E / 0 S |
| **Panel B: RD Validity, Odd-Year Expiration Drift, and Dec 2026 Renewal Echo** | Sample / Window | Left / Pre | Right / Post | Test Statistic | Diagnostic Verdict |
| Symmetric Density Continuity (`h=60d`) | $N=12,209$ | — | $\Delta\hat{f}=-0.000057$ | $t=-0.481$ ($p=0.6308$) | No birthday manipulation |
| Heaping-Free Density (Drop Jul 1 & 4) | $N=12,209$ | `h=60d` $p=0.9347$ | `h=90d` $p=0.076$ | 21–23 `h=90d` $p=0.026$ | Smooth; spring peak in all years |
| Covariates & Pre-Window Bond Match | $\pm 120$d ($N=18,053$) | 5 covariates balanced | Match: $-1.53$ pp | $p\ge 0.051$ / $p=0.315$ | 99.03% active renewers matched |
| Anniversary Alignment (±15d) | All (24,683) / Active (18,053) | 2-yr: 72.7% / 53.0% | 10+ yr: 36.5% / 35.3% | Overall: 51.5% / **42.6%** | Active renewers lower; compliers uninterrupted |
| Odd-Year Expiration Drift (Non-Renewed) | 2024 Non-Renewals | All: 5.1% (10+: 12.4%) | All: 11.3% (10+: 27.9%) | **2-yr cohort: 0.0% / 0.0%** | Drives baseline slope; 0% in 2-yr cohort |
| Dec 2026 Active-Registry Renewal Echo | 2024 Renewers (8 bins) | [-120, 0): 73.8–75.0% | [0, +120): 73.2–75.8% | Range: 73.2–75.8% | Left-side firms hit 2.5$\times$ in Spring 2026 |

## T2

| **Panel A: Incumbent Non-Renewal (Exit, $\pm 120$d)** | (1) All Linear RD-DiD | (2) All Quad ($p=2$) RD-DiD | (3) All Pure 2024 ($p=1$) | (4) 2-Yr Zero-Drift Linear | (5) 2-Yr Zero-Drift Quad | (6) 2-Yr Zero-Drift Pure '24 ($p=1$) |
|---|---:|---:|---:|---:|---:|---:|
| **Reduced-Form ITT (pp)** | **$-0.20$** | **$+1.92$** | **$+1.48$** | **$+0.32$** | **$+0.40$** | **$+3.39^{*}$** |
| *(Day-Clustered SE)* | (1.49) | (2.24) | (1.28) | (2.42) | (3.54) | (2.02) |
| Full-Cycle First Stage (pp) [$F$] | $+42.6$ [546] | $+34.0$ [152] | $+42.5$ [545] | $+56.5$ [551] | $+52.2$ [177] | $+56.4$ [550] |
| **Full-Cycle Wald LATE (pp)** | $-0.47$ | $+5.64$ | $+3.49$ | $+0.57$ | $+0.77$ | $+6.00^{*}$ |
| *(Delta-Method SE)* | (3.51) | (6.61) | (3.00) | (4.28) | (6.77) | (3.59) |
| 95% CI (Full-Cycle LATE) | $[-7.35, +6.41]$ | $[-7.31, +18.59]$ | $[-2.39, +9.37]$ | $[-7.82, +8.96]$ | $[-12.49, +14.04]$ | $[-1.03, +13.04]$ |
| Odd-Year Drift Share (L / R %) | 5.1 / 11.3 | 5.1 / 11.3 | 5.1 / 11.3 | **0.0 / 0.0** | **0.0 / 0.0** | **0.0 / 0.0** |
| Cohort-Year FE / Poly Order | Yes / $p=1$ | Yes / $p=2$ | No / $p=1$ | Yes / $p=1$ | Yes / $p=2$ | No / $p=1$ |
| 2024 Observations ($N$) | 24,683 | 24,683 | 24,683 | 8,104 | 8,104 | 8,104 |
| **Panel B: Organic Cross-Carrier Switching ($\pm 120$d)** | (1) Pure 2024 Tight | (2) RD-DiD Tight | (3) Donut $\pm 15$d RD-DiD | (4) Full Cycle RD-DiD | (5) All Carriers Pure '24 | (6) Uncond. Joint 2SLS |
| **Fuzzy 2SLS LATE (pp)** | **$+5.21^{***}$** | **$+5.57^{***}$** | **$+5.92^{***}$** | **$+9.71^{***}$** | **$+6.44^{***}$** | **$+5.38^{***}$** |
| *(Day-Clustered SE)* | (1.65) | (1.85) | (1.91) | (3.00) | (1.92) | (1.83) |
| 95% Confidence Interval | $[+1.98, +8.43]$ | $[+1.94, +9.19]$ | $[+2.17, +9.66]$ | $[+3.82, +15.59]$ | $[+2.67, +10.21]$ | $[+1.79, +8.98]$ |
| Reduced-Form ITT (SE) | $+2.86^{***}$ (0.92) | $+3.05^{***}$ (1.03) | $+3.74^{***}$ (1.18) | $+4.17^{***}$ (1.32) | $+3.36^{***}$ (1.03) | $+1.25^{***}$ (0.44) |
| First-Stage Jump (pp) [$F$] | $+54.8$ [515] | $+54.9$ [515] | $+63.2$ [692] | $+43.0$ [466] | $+52.2$ [601] | $+23.2$ [429] |
| Lee (2009) Sharp Bounds | $[+5.05, +5.22]$ | $[+5.29, +8.68]$ | — | — | — | No trim required |
| Lee Bootstrap Lower $p_5$ (1-s $p$) | $-5.21$ ($p=0.212$) | $-1.77$ ($p=0.093$) | — | — | — | Inclusion $p=0.61$ |
| Clean Baseline / Cohort-Year FE | 2.92% / No | 2.92% / Yes | 2.92% / Yes | 4.84% / Yes | 2.92% / No | 1.24% / Yes |
| 2024 Observations ($N$) | 10,510 | 10,510 | 9,353 | 10,479 | 13,354 | 24,683 |

## T3

| **Panel A: Washington Monthly Entrants (Calendar-Month FE, NW $L=3$)** | 60m Level DiD (SE) | 60m Detrended (SE) | 48m Detrended (SE) | Year 1 $\to$ Year 2 | Timing / Trend Check |
|---|---:|---:|---:|---:|---|
| Total Entrants $\ln(\text{CC}_{\text{tot}}/\text{EC}_{\text{ctrl}})$ | $-0.0952$ (0.0596) | $-0.0703$ (0.1031) | $-0.1748$ (0.1196) | $-0.154^{***}$ $\to$ $-0.037$ | Year-2 rebound ($p=0.64$) |
| General Entrants $\ln(\text{CC}_{\text{GEN}}/\text{EC}_{\text{ctrl}})$ | $-0.1244^{**}$ (0.0591) | $-0.0896$ (0.1010) | $-0.1989^{*}$ (0.1178) | Jul '24: -15.3% | 743$\to$629 (1-month drop) |
| Specialty Entrants $\ln(\text{CC}_{\text{SPEC}}/\text{EC}_{\text{ctrl}})$ | $+0.0039$ (0.0634) | $-0.0078$ (0.1135) | $-0.0920$ (0.1297) | Jul '24: $-8.5\%$ | Flat volume; no surge |
| WA Specialty Share (pp, Single-State) | **$+2.25^{***}$** (0.34) | **$+1.48^{***}$** (0.53) | **$+1.87^{***}$** (0.62) | $+2.14^{***}$ $\to$ $+2.36^{***}$ | Pre-24m slope $p=0.854$ |
| **Panel B: Cross-State Placebo — Oregon CCB vs. Washington (2022Q1–2026Q2, 18 Qtrs, QFE)** | Pre Mean (22Q1–24Q2) | Post Mean (24Q3–26Q2) | QFE Step (No Trend, HC1) | QFE Step (Linear Trend, HC1) | 2024Q2 $\to$ 2024Q3 Shift |
| Washington Specialty Share (Untruncated) | 21.83% | 23.96% | $+2.30^{***}$ (0.39) | $+1.08$ (0.65) | $+1.53$ pp (GEN -22.5%) |
| Washington Specialty Share (Active-Only) | 20.56% | 23.01% | $+2.49^{***}$ (0.56) | $+0.87$ (0.91) | $+2.14$ pp (apples-to-apples) |
| **Oregon CCB Residential Specialty (Active-Only)** | 13.72% | 15.94% | **$+2.23^{***}$** (0.59) | $+1.46$ (0.95) | $+1.23$ pp (GEN -17.1%) |
| **Cross-State DiD: WA (Active) − OR (Active)** | — | — | **$+0.26$** (0.79, $p=0.74$) | **$-0.60$** (1.37, $p=0.67$) | Regional PNW cycle absorbs trend |
| *Auxiliary WA QCEW Stock* $\ln(\text{Est}_{238}/\text{Est}_{2361})$ | DiD $-0.0034$ | SDID $-0.0071$ | RI $p=0.915$ | Stock MDE 8.6% | 1-yr pass-through 1.5–2.5% |

## T4

| **Panel A: Firm-Tenure Switching Gradient (Tight Window, $N_{2024}=10,510$)** | $N_{2024}$ | Clean Base (%) | Tight ITT (SE) | Tight FS (%) | 2SLS LATE (SE) | +Carrier FE LATE (SE) |
|---|---:|---:|---:|---:|---:|---:|
| 2 yr (First Renewal) | 2,268 | 4.63% | $+5.46^{**}$ (2.70) | 73.7% | $+7.41^{**}$ (3.65) | $+7.05^{*}$ (3.71) |
| 4 yr | 1,234 | 3.46% | $+1.08$ (2.60) | 57.0% | $+1.90$ (4.52) | $+2.62$ (4.67) |
| 6–8 yr | 2,704 | 3.45% | $+1.48$ (2.16) | 56.0% | $+2.65$ (3.81) | $+1.89$ (3.85) |
| **10+ yr (Back-Book)** | 4,304 | 1.62% | $+3.90^{***}$ (1.29) | 44.0% | **$+8.87^{***}$ (2.95)** | **$+8.54^{***}$ (2.96)** |
| 4+ yr (All Veterans) | 8,242 | 2.54% | $+2.59^{**}$ (1.09) | 50.1% | $+5.17^{**}$ (2.15) | $+4.97^{**}$ (2.18) |
| *Difference: 10+ yr minus 2 yr (Two-Sided Test)* | — | — | Pure '24 ITT: $+4.21^{***}$ vs. $+3.56$ | FS gap $-29.6$ pp | $+1.46$ ($p=0.76$) | Drop Lib. 10+: $+8.27^{**}$ |
| **Panel B: Alternative-Mechanism Exclusion & Untruncated Conduct** | $N_{2024}$ | Benchmark / Pre | Primary Estimate (SE) | Alt. / Full Cycle | $p$-value | Identification Takeaway |
| Already Credit-Scored General 10+ yr ($12k $\to$ $30k) | 3,097 | Above $10k pre | **$+7.44^{**}$** (3.37) | $+10.64^{*}$ (5.52) | 0.0271 | Rules out pure $10k credit cliff |
| Threshold-Crossing Specialty 10+ yr ($6k $\to$ $15k) | 1,207 | Crosses $10k | $+13.03^{*}$ (6.82) | $+21.55^{**}$ (9.82) | 0.0561 | GEN vs. SPEC diff $p=0.46$ |
| Bond-Number Rider Audit (12 Carriers, Stayers) | 30,276 | **95.42% same ID** | $r_{\text{LL}}=+0.068$ | $r_{\text{Sw}}=-0.210$ | — | Rules out universal rewrite friction |
| Captive Agency Channel (State Farm, LL $\pm 120$d) | 545 stayed | Captive agents | **$+12.87^{*}$** (6.55) | Same-ID: 97.1% | 0.0508 | Rules out pure broker book-rolling |
| Drop Liberty Mutual (+ All Run-Off Books, Tight) | 9,516 | Excl. 0111/0084/2538 | **$+4.83^{**}$** (1.97) | Pure '24: $+4.58^{**}$ (1.79) | 0.0142 | Rules out single-carrier Liberty artifact |
| Conduct: 540-Day License Suspensions (Donut vs. '23) | 13,562 | 8.66% $\to$ 8.58% | $-0.60$ (0.66) | LL: $+1.81$ / '22–'23: $-1.25^{**}$ | 0.366 | Sign flips across specs; inconclusive |
| Conduct: Legal Bond Impairments (540-Day Donut) | 10,134 | 0.09% annual | $+0.05$ (0.10) | — | 0.603 | Low base reflects RCW 18.27.040(3) |

## T5

| One-Step Off-Diagonal PPML Gravity ($i \ne j$, Origin FE) | (1) All-12 Post (Main) | (2) Drop CNA & NW | (3) Pre-Reform (23–24Q2) |
|---|---:|---:|---:|
| **Log Disjoint New-Entrant Share ($\hat{\beta}_{\text{NE}}$)** | **$+0.904^{***}$** | $+0.974$ | $+1.552^{*}$ |
| *(Exact $CV_{3J}$ Cluster-Jackknife SE)* | (0.087) | (0.675) | (0.820) |
| [$CV_{3J}$ $t_{G-1}$-stat / $p$-value] | $[+10.43, p < 0.001]$ | $[+1.44, p=0.183]$ | $[+1.89, p=0.085]$ |
| **Log Legacy Incumbent Stock ($\hat{\beta}_{\text{Inc}}$)** | $-0.048$ | $-0.223$ | $-0.673$ |
| *(Exact $CV_{3J}$ Cluster-Jackknife SE)* | (0.053) | (0.695) | (0.824) |
| Finite-Sample Joint $F(2, G-1)$: $H_0=(1,0)$ | **$F(2,11)=0.95$ ($p=0.416$)** | $F(2,9)=0.58$ ($p=0.578$) | $F(2,11)=0.46$ ($p=0.646$) |
| Leave-One-Destination-Out Range ($\hat{\beta}_{\text{NE}}$) | $[+0.85, +0.95]$ | Drop Merchants: $+0.31$ | $[+0.84, +1.96]$ |
| Regressor Collinearity $\text{corr}(\ln \text{NE}, \ln \text{Inc})$ | 0.69 | 0.84 | 0.86 |
| Off-Diagonal Cells / Bilateral Switches / Clusters $G$ | 132 / 351 / 12 | 90 / 128 / 10 | 121 / 177 / 12 |
| *Origin-Side Diagnostics (All-12 / 8-Group)* | Outflow $r=+0.285$ ($p=0.369$) | 8-Grp Mean $+10.22^{***}$ ($p=0.0078$) | Cochran $Q_{\text{LL}}=11.90$ ($p=0.371$) |

## T6

| **Panel A: WA 2SHB 1534 ($12k $\to$ $30k) Intensive Break-Even $\Delta\delta^*$ (MN 0.34% Base)** | $c_{\text{cap}}=5$ bps | $c_{\text{cap}}=10$ bps | $c_{\text{cap}}=15$ bps | $c_{\text{cap}}=25$ bps | Parameter Provenance |
|---|---:|---:|---:|---:|---|
| Baseline $\Delta W$ at $\Delta\delta=0$ ($\delta_{\text{ext}}=0\%$) | +$6.02 | **-$2.98** | -$11.98 | -$29.98 | Empirical: MN 0.34% / $27.5k |
| **Required Incremental $\Delta\delta^*$ ($\%$ of Defaults; $\delta_{\text{ext}}=0\%$ / 10%)** | **0.0%** / 0.0% | **2.2%** / 3.3% | **8.9%** / 10.0% | **22.3%** / 23.5% | Calibrated: $\lambda=1.75, \kappa=0.25$ |
| **Panel B: Procedural Litigation Plane ($C_{\text{RF}} \times C_{\text{bond}}$, 10 bps, $\delta=10\%$) & RCW 18.27.040(6)** | $C_{\text{bond}}$ = $0 | $C_{\text{bond}}$ = $2.5k | $C_{\text{bond}}$ = $5k | $C_{\text{bond}}$ = $10k | Statutory Benchmark |
| Public-RF Cost ($C_{\text{RF}}$ = $0) | **Pure RF $30k** (+$9.2) | **Pure RF $30k** (+$9.2) | **Pure RF $30k** (+$9.2) | **Pure RF $30k** (+$9.2) | MD Administrative OAH Hearing |
| Public-RF Cost ($C_{\text{RF}}$ = $2.5k) | **Surety $15k** (+$5.7) | No Mandate ($0) | No Mandate ($0) | No Mandate ($0) | Moderate judicial filing hurdle |
| Public-RF Cost ($C_{\text{RF}}$ = $5k) | **Surety $15k** (+$5.7) | No Mandate ($0) | No Mandate ($0) | No Mandate ($0) | VA / MN Civil Judgment Rule |
| Public-RF Cost ($C_{\text{RF}}$ = $10k) | **Surety $15k** (+$5.7) | No Mandate ($0) | No Mandate ($0) | No Mandate ($0) | Superior Court full litigation |
| **RCW 18.27.040(6): Pretrial Settlement ($\phi_{\text{settle}}$)** | $\phi=0\%$: -$19.15 | $\phi=50\%$: -$7.39 | $\phi=75\%$: -$0.95 | $\phi=100\%$: **+$5.74** | Admin gain: **+$25–$30/yr** |
| **RCW 18.27.040(6): Pure Fee-Shifting ($\phi_{\text{shift}}$)** | $\phi=0\%$: -$19.15 | $\phi=50\%$: -$14.85 | $\phi=75\%$: -$12.43 | $\phi=100\%$: **-$9.56** | **Wedge $\theta C_{\text{litig}}$ = $15.30/yr** |
| **Panel C: Extensive $\delta^*$, Servicing, Deconvolution, Type-I Exclusion, & IO Switching Friction** | 5 bps / Tight | **10 bps / Full** | 15 bps / Alt. | 25 bps / Alt. | Best Non-Surety / Bridge |
| MN DLI Actual (0.34%, $f_{\text{serv}}$ = $12): $W(\delta=0)$ / $\delta^*$ | +$2.85 (**4.8%**) | **-$8.85 (12.4%)** | -$14.63 (15.7%) | -$24.63 (22.3%) | Pure RF +$9.23/yr |
| Servicing Sensitivity ($f_{\text{serv}}$ = $5 Symm. / $8 / $0) | **Symm. $5: 0.0%** (beats RF) | **Symm. $5: 7.6%** | $f_{\text{serv}}$ = $8: 9.7% | $f_{\text{serv}}$ = $0: 4.2% | Sensitive to assumed $f_{\text{serv}}$ |
| VA DPOR (0.07%) & MD MHIC (0.34% Remod.): $\delta^*$ | VA: $>99\%$ (-$17.45) | VA: $>99\%$ (-$22.45) | MD 10 bps: 34.4% | MD 25 bps: 70.3% | Both: No Mandate ($0) optimal |
| Joint $L > 5,000$ Left-Truncation Deconvolution (MN & VA) | MN 5 bps: 5.0% | **MN 10 bps: 12.8%** | MN $\theta_{\text{lat}}=0.380\%$ ($28.9k) | VA $\theta_{\text{lat}}=0.200\%$ ($5.6k) | Loss conserved; VA No Mandate |
| **Type-I False Exclusion (Solvent Surplus $2k/yr)** | 0.25% ($5/yr): 8.5% | **0.25%: 15.7%** | **0.50% ($10/yr): 19.0%** | **1.0–2.0%: 25.6–38.8%** | Kleiner & Soltas (2023) hurdle |
| **IO Switching Friction ($50–$100/switch; 5-yr flow)** | Tight (5.57 pp): **$0.56–$1.11/yr** ($2.79–$5.57 1x) | Full (9.71 pp): **$0.97–$1.94/yr** ($4.86–$9.71 1x) | Markup transfer = $0 net $W$ | Skims $\kappa_L$ (Eq. 2) | Amortized at $\tau_{\text{turn}}=0.20$ |

## TA1

| Surviving NAIC Parent Group (min $n \ge 50$) | Type | Stayed Upg. | **Same-ID Rider %** | **OOS / In-Sample Bl. %** | **GEN / SPEC Sw %** | **LL $\pm 120$d (SE)** |
|---|---|---:|---:|---:|---:|---:|
| **Panel A: All-12 Surviving WA Carriers — Rider Share (95.42%), Strictly OOS (`z in [+121,+183]`) vs. In-Sample Blanket Share, & Local-Linear RD ($Q_{\text{LL}}=11.90, p=0.371$)** | | | | | | |
| Travelers Group (`3548`) | Multi-Line P&C | 1,911 | **92.62%** | **30.1%** / 15.9% | 21.6% / 22.4% | $+3.12$ (6.54) |
| Tokio Marine HCC (ACIC / U.S. Surety) (`3098-ACIC`) | Monoline Surety | 2,886 | **95.77%** | **20.4%** / 7.6% | 30.6% / 28.2% | $+5.11$ (4.25) |
| State Farm Group (`0176`) | Multi-Line P&C | 545 | **97.06%** | **25.0%** / 12.9% | 22.3% / 6.0% | $+12.87^{*}$ (6.55) |
| Liberty Mutual (Ohio Cas / AmStates / Safeco) (`0111`) | Multi-Line P&C | 3,569 | **93.50%** | **88.3%** / 77.6% | 9.9% / 10.3% | $+12.33^{***}$ (4.19) |
| Western National Mutual (`0309`) | Multi-Line P&C | 455 | **97.14%** | **0.0%** / 2.9% | 14.8% / 14.0% | $+0.55$ (9.37) |
| Markel (SureTec) (`0785`) | Monoline Surety | 323 | **97.21%** | **81.2%** / 72.0% | 16.6% / 18.2% | $-21.41$ (16.42) |
| Sompo International (Lexon / Bond Safeguard) (`3219`) | Multi-Line P&C | 2,542 | **98.07%** | **50.0%** / 38.6% | 14.8% / 12.8% | $+1.80$ (3.61) |
| CNA Financial (Western Surety) (`0218`) | Multi-Line P&C | 9,145 | **95.63%** | **14.4%** / 4.1% | 17.2% / 13.3% | $+2.03$ (2.31) |
| Merchants Bonding Group (`3479`) | Monoline Surety | 807 | **96.16%** | **22.2%** / 23.6% | 15.9% / 16.6% | $+2.00$ (9.43) |
| RLI Corp (RLI / CBIC) (`0783`) | Monoline Surety | 6,275 | **96.99%** | **9.4%** / 4.3% | 9.3% / 9.8% | $+2.35$ (2.49) |
| Old Republic Group (`0150`) | Multi-Line P&C | 806 | **92.93%** | **30.3%** / 38.3% | 19.2% / 23.1% | $+14.54$ (9.93) |
| Nationwide Group (`0140`) | Multi-Line P&C | 1,012 | **87.25%** | **84.2%** / 70.9% | 7.1% / 7.1% | $-4.81$ (9.43) |
| **Panel B: Top Bilateral Corridors, Predetermined Switcher Covariates, & Extra Carrier Exits** | | | | | | |
| Top 5 Bilateral Switching Corridors | Flow Share | 358 $\to$ 599 (+241) | Top-5: **73.0%** | North River: 21.9% | CNA$\to$C&F (26$\to$47); ACIC$\to$CNA (13$\to$31); ACIC$\to$C&F (16$\to$23); CNA$\to$NW (20$\to$22); ACIC$\to$NW (6$\to$22) | — |
| Predetermined Covariates (Switchers $N=599$ vs. Stayers $N=4,379$) | Uncensored Only | Inc: 84.47% vs. 83.74% | Sole: 14.36% vs. 15.30% | Spec: 22.54% vs. 25.14% | Sole $-0.94$ ($p=0.55$) | Tenure 8.09 vs. 9.00 yr ($p=0.0025$) |
| Additional Carrier-Exit Audit (Great American `0084` / AmTrust `2538`) | Exited / Run-Off | GA '23: 12.1% (7/58) | **GA '24: 62.0% (57/92)** | **AmTrust '21: 66.8% (179/268)** | AmTrust '22: 59.1% | Excluded w/ Hartford & C&F from organic sample |
| **Panel C: Unbroken-Cycle Continuous Incumbents (`pre_bond_aligned_15d=1`) vs. Offset (`=0`) — Tight vs. Wide Audit** | `pba=1 / 0` $N_{2024}$ | Tight Base Ratio | **Wide Base Ratio** | **Tight `pba=1` LATE (SE)** | **Wide `pba=1` LATE (SE)** | Tight `pba=0` LATE (SE) |
| 2 yr (First Renewal) | 1,149 / 1,119 | 5.65/3.47 (1.63$\times$) | 7.17/6.96 (**1.03$\times$**) | $+3.76$ (6.23) | $+0.60$ (9.47) | $+10.43^{**}$ (4.18) |
| 4 yr | 554 / 680 | 4.13/2.46 (1.68$\times$) | 6.14/5.62 (**1.09$\times$**) | $+5.69$ (7.02) | $+17.71^{*}$ (10.42) | $-4.83$ (7.48) |
| 6–8 yr | 1,448 / 1,256 | 4.56/2.13 (2.14$\times$) | 5.68/5.08 (**1.12$\times$**) | $+6.44$ (5.38) | $+8.91$ (9.13) | $-2.02$ (4.86) |
| **10+ yr (Veteran)** | 1,907 / 2,397 | 2.32/1.05 (2.21$\times$) | 3.11/3.02 (**1.03$\times$**) | $+13.10^{**}$ (5.13) | $+18.15^{**}$ (8.40) | $+5.72$ (3.94) |
| **Panel D: Strictly Out-of-Sample (`z in [+121,+183]`) July 1 Blanket Statutory Rider Rollout (Equal 200d Window)** | Scope / Sample | Equal-200d DDD (SE) | No-Left-Trunc $[+16,+44]$ | Exact RI $p$ (2s / 1s) | Alt. Window / DiD | Diagnostic Verdict |
| OOS Blanket Tier ($\ge 50\%$ Top-4 vs. 8 $\le 30.3\%$) | $N=3,423$ ($G=12$) | $-2.38$ (2.28) | $-1.67$ (2.25) | 0.461 / 0.248 | 2024 DiD $-3.10$ pp | Natural OOS break; statistically null |
| OOS Major-2 Blanket ($>80\%$ OOS, $G_1=2$, RI Only) | $G=11$ (Drop Markel) | $-4.76$ pp (RI only) | $-2.78$ pp (RI only) | 0.291 / 0.182 | NLT RI 1s 0.309; DiD $-5.07$ | CRVE omitted ($G_1=2$); statistically null |
| Continuous OOS All-12 Carrier-FE DDD (200d / 259d) | All 12 Carriers | $-3.11$ (3.55) | $-1.39$ (3.84) | RI 0.547 / CRVE 0.381 | 259d: $-3.53$ (4.96) | Consistent negative sign; imprecise OOS |

## TA2

| **Panel A: Auxiliary Four-State Macro Consistency (CA, OR, WA, NJ; 2019 Q1–2026 Q2) & 76 Border Pairs** | Sample | SDID / Pair $\hat{\tau}$ | SpRI / 2-Way $p$ | CS-DiD / Per-State / MDE |
|---|---:|---:|---:|---|
| **$\ln(\text{Estabs}_{238}/\text{Estabs}_{10})$ (Pooled 4-State)** | 4 tr / 45 ctrl | **$-0.0022$** | 0.852 | CS-DiD: $-0.0021$ ($p=0.853$); MDE 3.93% |
| DDD $\ln(\text{Estabs}_{2361}-\text{Estabs}_{2362})$ Res. vs. Comm. | 4 tr / 45 ctrl | $+0.0033$ | 0.898 | CS-DiD: $+0.0077$ ($p=0.763$); MDE 6.71% |
| **$\ln(\text{Emp}_{238}/\text{Emp}_{10})$ (W-2 Payroll, Pooled)** | 4 tr / 45 ctrl | **$-0.0301^{**}$** | 0.044 | CS-DiD: $-0.0429^{***}$ ($p=0.003$); MDE 4.10% |
| DDD $\ln(\text{Emp}_{2361}-\text{Emp}_{2362})$ Res. vs. Comm. | 4 tr / 39 ctrl | $+0.0407$ | 0.222 | CS-DiD: $+0.0407$ ($p=0.191$); MDE 9.28% |
| *Per-State Establishments* $\ln(\text{Estabs}_{238}/\text{Estabs}_{10})$ | CA / WA / OR / NJ | CA $-0.017$, WA $-0.021$ | OR $+0.032$, NJ $-0.002$ | WA 5–10$\times$ ridge ($N_{\text{eff}}=7.4$–19.3): $-0.018$ |
| ***Per-State W-2 Employment*** $\ln(\text{Emp}_{238}/\text{Emp}_{10})$ | **All 4 Negative** | **CA $-0.033$, WA $-0.034$** | **OR $-0.051$, NJ $-0.002$** | Shared West Coast rate downturn (-3.3% to -5.1%) |
| $\ln(\text{Estabs}_{238}/\text{Estabs}_{10})$ Border Pairs | 76 pairs (4,470) | $-0.0081$ (0.0337) | 0.818 | $1/m_c$: $-0.0097$ (WCB $p=0.732$); MDE 9.45% |
| $\ln(\text{Emp}_{238}/\text{Emp}_{10})$ Border Pairs | 70 pairs (3,884) | $-0.0290$ (0.0267) | 0.313 | $1/m_c$: $-0.0300$ (WCB $p=0.188$); MDE 7.47% |
| **Panel B: Macro Robustness, BLS BED Flows, & 2019–2024 NES Pre-Trend Falsification** | $\ln(\text{Estabs}_{238}/\text{Estabs}_{10})$ | DDD $\ln(\text{Estabs}_{2361}-\text{Estabs}_{2362})$ | $\ln(\text{Emp}_{238}/\text{Emp}_{10})$ | DDD / Diagnostic Note |
| All-4 Polyhedral ARP Hybrid HonestDiD $\Delta^{RM}(\bar{M}=0.5)$ | $[-0.0329, +0.0396]$ | $[-0.0627, +0.0572]$ | Breakdown $\bar{M}^*_{\text{eq5}}=0.849$ | Joint SE 0.0079 |
| West-Coast Long-Horizon HonestDiD (CA, OR, WA; $e\in[-6,+7]$) | $[-0.0635, +0.0786]$ | $[-0.0962, +0.1034]$ | 8-qtr avg $+0.0056$ | West $\bar{M}^*_{\text{eq5}}=0.374$ |
| Low-Reg. SDID ($0.1\zeta^*$) & Unpenalized SCM ($\zeta=0$) | $-0.0056$ / $+0.0115$ | $+0.0008$ / $+0.0083$ | $-0.0241$ / $-0.0315$ | $+0.0398$ / $+0.0478$ |
| Finalized 2025 Q4 Vintage Truncation (SDID, SpRI $p$) | $+0.0013$ (0.924) | $-0.0016$ (0.934) | $-0.0221$ (0.053) | $+0.0343$ (0.332) |
| LOSO: Drop Oregon / Drop Washington | $-0.0137$ / $+0.0042$ | $+0.0248$ / $+0.0003$ | $-0.0230$ / $-0.0287$ | $+0.0370$ / $+0.0341$ |
| BLS BED Construction Flows (2019 Q1–2026 Q1, SDID) | Open: $+0.15$ pp (0.568) | Close: $+0.32$ pp (0.249) | Net: $-0.08$ pp (0.817) | DDD vs. Prof: $-0.14$ pp (0.575) |
| Census NES 1099 DDD (238 − 541) & Pre-Trend Audit | CA+OR DDD: $+0.0059$ (0.638) | WA Pre 21$\to$23: $+0.0874$ | CA 23–24: $+0.0155$ ($p=0.778$) | WA 1099 +674$\to$+322 vs. W-2 -3,774 |
| **Panel C: U.S. 50-State Regime Context (2026) & Administrative API Crosswalk** | States / Source | Key Feature / Field | Coverage / Audit | Paper Term / Bond |
| Universal Delegated Surety (AK, AZ, CA, NJ, NM, NV, OR, SC, WA) | 9 states | 9 Boards / 3 Active RFs | 1 Net-Worth / Credit (11.1%) | Median Bond: $15,000 |
| State Net-Worth (10) / Pure RF (4) / Local-CGL (27) | 41 states | 10 NW / 9 RFs / 11 zero-instr. | Full 50-state audit in companion study | Median Bond: $0 |
| Washington License & Active Bond Registries | WA L&I `m8qx-ubtq` / `bzff-4fmt` | `contractorlicensenumber`, `bondaccountid`, `bondamount` | 161,602 firms; 177,416 active bonds (**0 E / 0 S**) | License / Active Bond Registry |
| Oregon CCB Active License Registry | Oregon CCB `g77e-6bhs` | `orig_quarter`, `endorsement_group`, `n_active_licenses` | 56,605 active licenses (`2022Q1–2026Q2` placebo) | Oregon CCB Placebo |
| Unbroken-Cycle Alignment & Tight Inclusion Indicators | Constructed from WA registries | `pre_bond_aligned_15d`, `in_org_tight`, `bshare_stay` | Predetermined indicators; OOS blanket $z\in[+121,+183]$ | Unbroken-Cycle / Blanket Share |

## TA3

| Bandwidth & Kernel Specification | $N_{2024}$ (Exit / Sw.) | Exit Tight-FS (RD-DiD / '24) | **Switch RD-DiD (SE)** | **Switch Pure '24 (SE)** | **Donut $\pm 15$d RD-DiD (SE)** |
|---|---:|---:|---:|---:|---:|
| **Panel A: Linear ($p=1$) Bandwidth $\times$ Kernel Sensitivity Matrix (Tight First Stage & Zero-Overlap Donut $\pm 15$d)** | | | | | |
| $\pm 120$ days — Uniform (Linear) | 24,683 / 10,510 | $-0.38$ / $+2.87$ | **$+5.57^{***}$** (1.85) | **$+5.21^{***}$** (1.65) | **$+5.92^{***}$** (1.91) |
| $\pm 120$ days — Triangular | 24,683 / 10,510 | $+1.32$ / $+2.99$ | **$+4.95^{**}$** (2.16) | **$+5.04^{***}$** (1.93) | **$+5.37^{***}$** (1.99) |
| $\pm 90$ days — Uniform | 18,318 / 7,805 | $+0.23$ / $+2.03$ | **$+4.44^{**}$** (2.16) | **$+4.36^{**}$** (1.92) | **$+4.48^{**}$** (2.17) |
| $\pm 90$ days — Triangular | 18,318 / 7,805 | $+2.18$ / $+2.86$ | **$+4.98^{*}$** (2.66) | **$+5.38^{**}$** (2.37) | **$+5.88^{**}$** (2.32) |
| $\pm 60$ days — Uniform | 12,290 / 5,211 | $+3.56$ / $+3.26$ | **$+5.75^{**}$** (2.93) | **$+6.42^{**}$** (2.64) | **$+6.96^{**}$** (2.89) |
| $\pm 60$ days — Triangular | 12,290 / 5,211 | $+3.65$ / $+3.62$ | **$+5.30$** (4.12) | **$+6.21^{*}$** (3.61) | **$+9.46^{**}$** (4.04) |
| $\pm 45$ days — Uniform | 9,196 / 3,896 | $+5.46$ / $+5.23$ | **$+6.89$** (4.55) | **$+7.45^{*}$** (4.06) | **$+12.65^{**}$** (5.84) |
| $\pm 45$ days — Triangular | 9,196 / 3,896 | $+2.87$ / $+2.82$ | **$+4.31$** (5.62) | **$+5.15$** (4.93) | **$+17.61^{*}$** (9.02) |
| **Panel B: Quadratic ($p=2/p=2$) Exit Cross-Checks, Switching Subgroups, AR Honest CIs, & Placebo** | $N_{2024}$ | Primary Est. (SE) | Alt. / Pure '24 (SE) | 95% CI / Honest Bound | Diagnostic Note |
| Exit $\pm 120$d Uniform ($p=2/p=2$, Tight-FS Cross-Check) | 24,683 | $+4.13$ (4.83) | $+3.20$ (4.28) | $[-5.35, +13.60]$ | Q-FS $+46.5$ ($F=212$); Full-FS in Table 2A |
| Exit $\pm 120$d Triangular ($p=2/p=2$, Tight-FS) | 24,683 | $+3.89$ (5.70) | $+2.97$ (5.16) | $[-7.29, +15.06]$ | Q-FS $+41.5$ ($F=139$); Full-FS in Table 2A |
| Exit $\pm 90$d Uniform ($p=2/p=2$, Tight-FS) | 18,318 | $+5.83$ (6.36) | $+4.56$ (5.73) | $[-6.63, +18.29]$ | Q-FS $+41.0$ ($F=124$); Full-FS in Table 2A |
| Exit 2-Yr Zero-Drift Pure 2024 ($p=2$, Full-Cycle FS) | 8,104 | ITT $+2.50$ (2.78) | Wald $+4.81$ (5.36) | $[-5.69, +15.32]$ | Symm. $p=1$ in Table 2A Col (6); $p=0.369$ |
| Year-FE Fuzzy CCT & AR Honest CIs (All / 10+ Yr Vet) | 10,510 / 4,304 | All CCT $+4.26$ ($p=0.185$) | 10+ CCT **$+12.28^{**}$** ($p=0.029$) | 10+ AR60: **$[+0.90, +38.55]$** | All AR60: $[-2.40, +14.55]$; Exit CCT $+5.35$ |
| Switching Subgroups: General / Specialty ($\pm 120$d Tight) | 7,906 / 2,604 | GEN $+6.16^{***}$ (2.33) | SPEC $+3.63$ (3.40) | Tier diff $p=0.54$ | SPEC $p=0.285$ (smaller $N$) |
| Switching Subgroups: Incorporated / Sole Proprietor | 8,832 / 1,584 | Inc $+4.51^{**}$ (2.06) | Sole $+10.92^{*}$ (5.61) | Sole $p=0.052$ | Broad across entity forms |
| Placebo: Untreated Electrical Contractors (RCW 19.28) | 1,008 | Tight ITT $+0.08$ (1.42) | Wide ITT $+1.08$ ($p=0.652$) | $p=0.954$ | Clean zero jump (0.0 pp FS) |
| **Panel C: 2021–2023 Seasonal Curvature, `rddensity`, & Odd-Year Drift Audit** | Sample ($N$) | Linear $\pm 120$d / Left | Quad / Right Check | $p$-value / Ratio | Structural Diagnosis |
| 2021–2023 Baseline Exit Curvature (All Pure CC) | $N=69,685$ | Linear $\pm 120$d: $+1.68^{**}$ (0.75) | Quad $\pm 120$d: **$-0.43$** (1.09) | Quad $p=0.692$ | Linear $\pm 60$d: $-0.14$ ($p=0.896$) |
| 2021–2023 Baseline 2-Yr Cohort Yearly Linear Jumps | 2021 / '22 / '23 | '21: $+3.18$ (2.34) | '22: $+0.08$ (2.63) | '23: **$+5.33^{**}$** ($p=0.025$) | Seasonal slope drives Pure '24 $p=1$ ($+3.39^{*}$) |
| 2021–2023 Baseline `rddensity` (Drop Jul 1 & Jul 4) | $N=101,286$ | `h=90d`: $t=+2.224^{**}$ ($p=0.0262$) | `h=60d`: $t=-1.715^{*}$ ($p=0.0864$) | 2024 `h=60d` $p=0.935$ | Spring peak drives `h=90d` in all years |
| 2024 Odd-Year Drift (Blank Exp. Year among Non-Renewed) | All / 2-Yr / 10+ | Left: 5.1% / 0.0% / 12.4% | Right: 11.3% / 0.0% / 27.9% | 2-yr drift: **0.0%** | Explains baseline exit slope in older firms |
