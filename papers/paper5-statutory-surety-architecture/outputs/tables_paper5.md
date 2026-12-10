# Sister Paper B — Auto-Generated Econometric Tables

## T1

| **Panel A: 50-State Residential Contractor Financial-Responsibility Taxonomy (2026)** | States ($N$) | State Board | Active RF | Net-Worth / FICO | Statewide CGL | Median Univ. Bond |
|---|---:|---:|---:|---:|---:|---:|
| Universal Delegated Surety Bond (`AK, AZ, CA, NJ, NM, NV, OR, SC, WA`) | 9 | 9 | 3 (33.3%) | 1 (11.1%) | 6 (66.7%) | $15,000 |
| State Net-Worth / Credit Screen (`AR, FL, GA, HI, LA, MD, NC, TN, UT, VA`) | 10 | 10 | 5 (50.0%) | 10 (100.0%) | 7 (70.0%) | $0 |
| Pure Public Recovery Fund (`AL, CT, MA, MN`) | 4 | 4 | 4 (100.0%) | 0 (0.0%) | 3 (75.0%) | $0 |
| Decentralized / Local / CGL Only (`11` zero-instrument boards; `16` local) | 27 | 11 | 0 (0.0%) | 0 (0.0%) | 7 (25.9%) | $0 |
| **All 50 U.S. States** | **50** | **34 (68%)** | **12 (24.0%)** | **11 (22.0%)** | **23 (46.0%)** | **$0** |
| **Panel B: Exact Finite-Sample Shavell Substitution Tests (Two-Sided Fisher Exact & Board-34 Freedman–Lane Regressions)** | Sample | `2×2` Cell Counts / Reg. Coef | Odds Ratio / HC3 SE | **Exact $p$-value** | Diagnostic Verdict | — |
| Fisher Exact: Universal Surety × State Net-Worth/FICO Screen | Board-34 | `1/9` vs `10/25` | OR `0.1875` | **0.2137** | Directional substitution; underpowered at $N=34$ | — |
| Fisher Exact: Universal Surety × State Net-Worth/FICO Screen | All-50 | `1/9` vs `10/41` | OR `0.3875` | **0.6624** | Cannot reject independence | — |
| Fisher Exact: Universal Surety × Active Public Recovery Fund | Board-34 / All-50 | `3/9` vs `9/25` (`9/41`) | OR `0.8889` / `1.7778` | **1.0000** / 0.6675 | No bond-vs-RF exclusion | — |
| Board-34 Freedman–Lane LPM: Net-Worth/FICO Screen on Univ. Bond | $N=34$ ($R^2=0.103$) | $\hat{\beta}=-0.2681$ | (0.1629) | 0.0976 | Marginal ($p<0.10$); active RF $p=0.901$ | — |
| Board-34 Freedman–Lane Log Bond: Net-Worth/FICO on $\ln(1+B)$ | $N=34$ ($R^2=0.108$) | $\hat{\beta}=-2.6493$ | (1.5933) | 0.0858 | Consistent negative sign; non-robust to Fisher | — |

## T2

| Institutional Dimension / Political-Economy Benchmark | Retail Auto Dealers (`NAICS 4411`) | Residential Contractors (`NAICS 238`) | Cross-Sector Ratio / Test | Statutory / Economic Interpretation |
|---|---:|---:|---:|---|
| **Universal Statewide Surety Mandate Prevalence** | **50 / 50 (100.0%)** | **9 / 50 (18.0%)** | Dealer > Univ: `48/50 (96.0%)` | Wilcoxon $z=6.12$ ($p<0.0001$) |
| Median Statutory Bond Face Value (All 50 States) | **$50,000** | **$0** | Univ-9 Med: `$15,000` | Within Univ-9: `7/9 (77.8%)` ($p=0.0169$) |
| Comparison Against Full Statutory Stack (Bond + RF Cap, $N=49$) | `$50,000` | `$0` | Dealer > Stack: `43/49 (87.8%)` | Wilcoxon $z=5.00$ ($p<0.0001$) |
| Zero Motor-Vehicle Sales-Tax States (`AK, MT, NH`; $N=3$) | Mean `$41,667` (Med `$50k`) | Only `AK` universal | vs 47 Tax States: `$42,553` | Spearman vs tax rate $\rho=-0.102$ ($p=0.482$) |
| Establishment Scale (Census CBP 2023 Median Payroll & Emp) | `$1,820,217` (`25.7` emp) | `$639,321` (`8.8` emp) | **`2.85×` payroll scale** | Concentrated dealer associations vs fragmented trades |
| Direct-Sales Franchise Ban States (`13` States vs `37` Non-Ban) | Mean `$45,000` | Mean `$41,622` | `+$3,378` higher in ban states | Dealer political cohesion co-varies with bond levels |
| Real Erosion & Administrative Friction (`2025` Home Value & Paper) | Bond/Home: `5.46%` (Univ-9) | `25-Yr HPI`: `+185.8%` | `24/50` wet-ink paper | Prof. legislatures adopt API ($\rho=-0.364, p=0.0093$) |

## T3

| California `$100,000` LLC Mandate Audit (`Census CBP`, `P/Z` Partnership-LLC vs. S-Corp Ratio) | California | Other-49 Median | CA vs. 49 Gap / DDD | **Exact State Rank** | Exact One-Sided $p$ |
|---|---:|---:|---:|---:|---:|
| **Panel A: 2023 Cross-Sectional Steady-State Organizational Lock-In (Post-Ban Equilibrium Levels)** | | | | | |
| Specialty Trade Contractors (`NAICS 238`, All Sizes) | `2.63%` (`P/Z=0.0449`) | `7.88%` (`0.1163`) | `0.39×` national ratio | **`#1 / 50` lowest** | **0.020** |
| Double Ratio: Construction / Auto Dealers (`238 / 4411`, All Sizes) | `0.2349` | `0.6068` | `-61.3%` below median | **`#1 / 50` lowest** | **0.020** |
| Micro Firms (`1–4` Employees, `NAICS 238` `P` Share) | `2.82%` (`P/Z=0.0527`) | `8.81%` (`0.1284`) | Small firms locked into S-Corp | `#2 / 50` lowest | 0.040 |
| Large Firms (`50+` Employees, `NAICS 238`, GL Mandated Elsewhere) | `3.32%` (`P/Z=0.0534`) | `6.89%` (`0.1085`) | Persists even when GL non-binding | `#13 / 50` lowest | 0.260 |
| **Panel B: True Longitudinal Changes (`2010–2011 → 2021–2023`, Post-`SB 392` Dynamic Trajectory — Non-Mislabeled Ranks)** | CA Log Change | Other-49 Median | CA − Median Log DDD | **True Change Rank** | Exact One-Sided $p$ |
| Construction vs. Auto Dealers (`NAICS 238 − 4411`, $N=50$) | $-0.5486$ | $-0.2885$ | **$-0.2601$** | **`#7 / 50` lowest** | 0.140 |
| Construction vs. Wholesale Trade (`NAICS 238 − 42`, $N=51$) | $-0.2395$ | $-0.1614$ | $-0.0781$ | `#19 / 51` lowest | 0.373 |
| Construction vs. Retail Trade (`NAICS 238 − 44–45`, $N=51$) | $-0.0870$ | $-0.1331$ | **$+0.0461$** | `#33 / 51` lowest (`#19` hi) | 0.647 |

## T4

| **Panel A: Zero-Hardcode Inverse Break-Even Annual Unremitted Sales-Tax Exposure $\Omega^*_{\text{tax}}$ (`$50k` Bond, $\rho_{\text{insolv}}=1.0$)** | `c_cap = 5 bps` | `c_cap = 10 bps` | `c_cap = 15 bps` | `c_cap = 25 bps` | Interpretation |
|---|---:|---:|---:|---:|---|
| $\lambda_{\text{tax}} = 1.15$ (Paper / API, $\delta=5\%$) | `$617` / `$252` | `$878` / `$513` | `$1,138` / `$773` | `$1,660` / `$1,295` | API cuts break-even hurdle by `~$195–$365/yr` |
| $\lambda_{\text{tax}} = 1.25$ (Paper / API, $\delta=5\%$) | `$390` / `$159` | `$555` / `$324` | `$719` / `$489` | `$1,049` / `$818` | API cuts break-even hurdle by `~$195–$365/yr` |
| $\lambda_{\text{tax}} = 1.30$ (Paper / API, $\delta=5\%$) | `$329` / `$134` | `$468` / `$273` | `$608` / `$413` | `$886` / `$691` | API cuts break-even hurdle by `~$195–$365/yr` |
| $\lambda_{\text{tax}} = 1.35$ (Paper / API, $\delta=5\%$) | `$285` / `$116` | `$405` / `$237` | `$526` / `$357` | `$767` / `$598` | API cuts break-even hurdle by `~$195–$365/yr` |
| $\lambda_{\text{tax}} = 1.30$ Zero Deterrence ($\delta=0\%$, Paper / API) | `$500` / `$239` | `$687` / `$426` | `$874` / `$612` | `$1,248` / `$986` | Upper bound when surety adds zero deterrence |
| $\lambda_{\text{tax}} = 1.30$ Independent Claims ($\rho=0.0$, $\delta=5\%$, Paper / API) | `$247` / `$52` | `$386` / `$191` | `$525` / `$330` | `$803` / `$609` | Zero shared-cap crowding-out lower bound |
| **Panel B: Audited Public Dealer Recovery Fund Benchmarks & Shared-Cap Consumer Crowding Out (`CVC § 11711`)** | Scope / Metric | Audited Value | Implied Per-Dealer-Yr | Welfare / Architecture Finding | Mechanism |
| California `CMVRC` Dealer Recovery Fund (`2025` Annual Report) | `132` filed / `52` paid | `$538,906` total paid | Paid: `$109.7` (Filed `$274.4`) | Consumer risk alone far below `$50k` bond cost | `11,000` licensed CA dealers; avg excess `$10,364` |
| Multi-Obligee Shared-Cap Crowding Out (`CVC § 11711`, VA `4.0×` Serial Factor) | `$50,000` shared cap | **`66.0%`** consumer loss | Zero-tax (`AK,MT,NH`) Paper: `-$126.3/yr` | Floorplan/tax liens exhaust shared cap first | Segregated consumer fund dominates shared cap |
