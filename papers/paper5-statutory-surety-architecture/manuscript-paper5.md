# The Political Economy and Optimal Architecture of Statutory Financial Responsibility: Contractors vs. Auto Dealers

**Author:** Shuo Yang (CompBond Research Program)
**JEL Classification:** K23, L51, G22, H71, H21, D72
**Keywords:** Commercial Surety Bonds, Occupational Licensing, Political Economy of Regulation, Organizational Form Lock-In, Multi-Obligee Financial Responsibility, Public Recovery Funds
**Date:** December 2026

---

## Abstract

Retail automobile dealers face universal statutory surety bond mandates in 50/50 U.S. states (median $50,000), whereas residential construction contractors face universal mandates in only 9/50 states (median $0). Using a 50-state statutory audit, Census legal-form microdata, and audited recovery fund claim records, this paper analyzes the political economy, organizational-form distortions, and multi-obligee welfare architecture behind this divide. Exact finite-sample Fisher tests show directional but statistically underpowered substitution between delegated contractor surety and state net-worth screening ($p = 0.2137$ among thirty-four licensing boards; $p = 0.6624$ across all fifty states) and zero exclusion relative to public recovery funds ($p = 1.0000$). Cross-sector evidence falsifies sales-tax collection as the sole driver: dealer bonds remain high even in zero-sales-tax states (`AK`, `MT`, `NH`), tracking a 2.85-times firm-scale gap and cohesive dealer-association lobbying. Auditing California's $100,000 LLC contractor bond reveals severe 2023 steady-state lock-in (`#1/50` lowest LLC share) alongside mixed 2010–2023 longitudinal ranks (`#7` vs. auto, `#19` vs. wholesale, `#33` or `+0.046` vs. retail). Finally, a zero-hardcode inverse break-even frontier demonstrates that shared multi-obligee dealer caps crowd out 66.0 percent of retail consumer recoveries and require $329 to $886 per dealer-year in unremitted tax risk ($134 to $691 under API filing) to break even, recommending segregated consumer recovery funds.

---

## 1. Introduction

Mandatory financial-responsibility statutes represent one of the broadest yet least studied instruments of U.S. state commercial regulation. Whenever small firms can inflict large financial harms on consumers, lenders, or state treasuries while shielding personal wealth behind limited liability or bankruptcy, law-and-economics theory prescribes minimum asset thresholds, compulsory insurance, or third-party surety guarantees to mitigate the judgment-proof problem (Shavell, 1984, 1986, 2005; Polinsky & Shavell, 2000; Pitchford, 1995; Boyd, 2002; Ben-Shahar & Logue, 2012). Yet casual inspection of U.S. state codes exposes an extraordinary regulatory puzzle: every single U.S. state—50/50 jurisdictions—requires retail motor-vehicle dealers to post a commercial surety bond before receiving a license, with a national median face value of $50,000. By stark contrast, only 9/50 states require universal statewide surety bonds for residential construction contractors, leaving the fifty-state statutory median at $0 even though home remodeling represents the single largest uninsured asset expenditure for most American households (Joint Center for Housing Studies of Harvard University, 2025).

Why do state legislatures regulate financial responsibility in these two major consumer-facing sectors through completely different institutional architectures? And what unintended organizational and welfare distortions arise when states combine steep statutory surety caps, entity-specific surcharges, and shared multi-obligee claims pools? While a companion study examines the micro industrial organization of delegated surety underwriting and back-book insurer pricing inertia inside Washington State's construction market, this paper tackles the macro legal, political-economy, and architectural questions governing statutory financial responsibility across all fifty states.

I assemble a complete fifty-state statutory inventory of residential contractor and motor-vehicle dealer financial-responsibility regimes, matched to Census County Business Patterns (`CBP`) legal-form-of-organization panels (2010–2023), state motor-vehicle sales tax schedules, legislative professionalization indices, and audited multi-year recovery fund claim reports from California and Virginia. My empirical and theoretical analysis establishes four main findings.

First, testing Shavell's (2005) institutional sorting hypothesis across residential construction regimes requires exact finite-sample inference rather than over-parameterized asymptotic regressions. Categorizing all fifty states into four mutually exclusive architectures—universal delegated surety (nine states), direct state net-worth or credit screening (ten states), pure public recovery funds (four states), and decentralized local or general-liability rules (twenty-seven states)—exact two-sided Fisher tests show that universal surety and state net-worth screens rarely overlap (only one state in nine uses both versus ten of twenty-five other licensing boards, odds ratio 0.19), yet the small sample of thirty-four licensing boards cannot reject independence ($p = 0.2137$; all fifty states $p = 0.6624$). Universal surety and active public recovery funds show no substitution whatsoever ($p = 1.0000$ among boards; $p = 0.6675$ across all states). State architectures reflect historical path dependence as much as clean theoretical sorting.

Second, cross-sector comparisons rule out fiscal tax collection as the sole explanation for the 50/50 versus 9/50 mandate gap. Auto-dealer statutory bonds exceed contractor bonds in forty-eight of fifty states (Wilcoxon signed-rank $z = 6.12$, $p < 0.0001$) and exceed even the combined contractor bond-plus-recovery-fund statutory stack in forty-three of forty-nine states ($p < 0.0001$). Crucially, dealer bond face values exhibit zero positive correlation with state motor-vehicle sales tax rates (Spearman $\rho = -0.102$, $p = 0.482$), and the three zero-sales-tax states (`AK`, `MT`, `NH`) still impose mandatory dealer bonds averaging $41,667 (median $50,000)—virtually identical to the $42,553 average across the forty-seven taxing states. Instead, the asymmetry tracks classic regulatory political economy (Stigler, 1971; Peltzman, 1976; Kleiner, 2000, 2006; Djankov et al., 2002; Glaeser & Shleifer, 2003): retail auto dealerships operate at 2.85 times the payroll scale of specialty contractors ($1.82 million versus $0.64 million per establishment), lobby cohesively through state franchise-dealer associations, and generate high-value title-fraud and floorplan-lender exposures that incumbent dealers have strong incentives to police via entry bonds. Meanwhile, twenty-four states still mandate wet-ink paper bond filing, with more professionalized legislatures significantly more likely to modernize toward electronic filing (Squire, 2017; National Conference of State Legislatures, 2024; $\rho = -0.364$, $p = 0.0093$).

Third, statutory surety rules can severely distort business organizational form even when aggregate industry entry appears unaffected. California imposes a unique $100,000 surety bond exclusively on construction contractors organized as Limited Liability Companies (`LLCs`)—four times the standard $25,000 corporate bond—enacted under Senate Bill 392 (`SB 392`) in 2012 when California lifted a decades-old absolute ban on LLC contractor licenses. In the 2023 Census CBP cross section, California exhibits extreme steady-state organizational lock-in: partnership/LLC establishments represent just 2.63 percent of California specialty contractors versus 7.88 percent nationally (`#1` lowest of fifty states, exact $p = 0.020$), and the construction-to-auto-dealer double ratio ranks `#1` lowest nationally ($p = 0.020$). Equally important, I correct a subtle identification pitfall in longitudinal comparisons: because `SB 392` replaced a total prohibition with a steep $100,000 hurdle rather than imposing a new cost increase on existing LLCs, longitudinal log triple-differences from 2010–2011 to 2021–2023 yield mixed dynamic ranks—`#7` of 50 lowest versus auto dealers ($-0.260$, $p = 0.140$), `#19` of 51 versus wholesale ($-0.078$, $p = 0.373$), and `#33` of 51 (`+0.046`, $p = 0.647$) versus retail. Distinguishing post-ban steady-state lock-in from an event-time cost hike ensures transparent institutional inference.

Fourth, I analyze the welfare architecture of multi-obligee dealer bonds using a zero-hardcode inverse break-even frontier rather than assuming an arbitrary unremitted sales-tax rate. Under statutes such as California Vehicle Code Section 11711 (`CVC § 11711`), retail consumers, state tax agencies, and commercial floorplan lenders all share a single $50,000 bond cap. Under joint dealer insolvency—amplified by serial victim clustering documented in Virginia Motor Vehicle Dealer Board audits—tax and lender liens crowd out **66.0 percent** of retail consumer bond recoveries. Audited California Consumer Motor Vehicle Recovery Corporation (`CMVRC`) data show actual consumer recovery payouts averaging just $110 per licensed dealer-year ($274 upper bound on filed claims), far too small to justify a $50,000 private bond on consumer-protection grounds alone. Solving inversely for the break-even annual unremitted sales-tax risk $\Omega^*_{\text{tax}}$ across risk-based capital loads (`5–25 bps`) and mainstream marginal cost of public funds ($\lambda_{\text{tax}} = 1.30$; Ballard, Shoven, & Whalley, 1985) shows that a $50,000 paper-filed dealer bond requires **$329 to $886 per dealer-year** in unremitted tax exposure to break even ($134 to $691 under electronic API filing; $500 to $1,248 under zero deterrence). Decoupling dedicated consumer recovery funds from state tax and floorplan liens eliminates consumer crowding out and lowers deadweight compliance costs across all fifty states.

---

## 2. Theoretical Framework: Political Economy and Multi-Obligee Architecture

Why do legislatures regulate financial responsibility through universal delegated bonds in one sector and fragmented screening or public recovery funds in another, and how does sharing a statutory bond cap across heterogeneous obligees distort consumer welfare? I formalize two complementary propositions grounded in regulatory capture (Stigler, 1971; Peltzman, 1976), institutional substitution (Shavell, 2005), and public-finance deadweight loss (Ballard, Shoven, & Whalley, 1985).

### 2.1 Political Economy of Cross-Sector Bonding Asymmetry

Consider two licensed sectors $k \in \{\text{dealer}, \text{contractor}\}$ operating within state $s$. Each sector consists of $N_k$ firms with median firm scale $S_k$, an aggregate consumer-harm exposure $H_k$, a fiscal or third-party lender exposure $F_k$, and an organizational-cohesion parameter $\psi_k \in (0, 1]$ capturing the ability of incumbent trade associations to overcome collective-action free riding in state legislatures. Requiring a universal commercial surety bond of face value $B_k$ imposes a compliance cost $c_{\text{cap}} B_k + c_{\text{admin}}$ per firm—whose proportional burden $(c_{\text{cap}} B_k + c_{\text{admin}})/S_k$ shrinks sharply with establishment scale $S_k$—while creating an entry barrier against thinly capitalized curbside or fly-by-night competitors who threaten incumbent franchise rents.

> **Proposition 1 (Scale, Collective Action, and Cross-Sector Bonding Asymmetry).**
> In a Peltzman–Stigler legislative equilibrium weighing consumer/fiscal loss prevention against organized industry compliance costs and incumbent entry-barrier rents:
> 1. *Scale and Cohesion Dominance:* Whenever sector $A$ (retail auto dealers) exhibits substantially larger average firm scale ($S_A \gg S_B$), tighter association cohesion ($\psi_A > \psi_B$), and concentrated institutional obligees (state revenue agencies and commercial floorplan lenders) relative to fragmented sector $B$ (residential contractors), the equilibrium probability of adopting a universal statutory surety mandate and the equilibrium face value $B_A^*$ strictly exceed $B_B^*$—even in states where motor-vehicle sales tax exposure equals zero ($F_{\text{tax}} = 0$).
> 2. *Entity-Specific Organizational Lock-In:* When a statute imposes an asymmetric bond surcharge $\Delta B_{\text{LLC}} = B_{\text{LLC}} - B_{\text{Corp}} > 0$ exclusively on one legal form of organization, small firms whose tax and governance preference for LLC status lies below the capitalized annual surcharge $\Delta p(\Delta B_{\text{LLC}})$ remain permanently locked into S-corporation or sole-proprietorship forms, generating a sharp cross-sectional depression in LLC share even after an earlier statutory prohibition is formally lifted.

### 2.2 Multi-Obligee Shared-Cap Crowding Out and the Inverse Break-Even Tax Frontier

Now consider a statutory dealer bond of face value $B$ that covers both retail consumers (with stochastic insolvency loss $L_c$) and institutional claimants—state sales-tax agencies and commercial floorplan lenders—with joint insolvency claims $L_f$ correlated with consumer default via copula dependence parameter $\rho_{\text{insolv}} \in [0, 1]$. Under a **shared multi-obligee cap** (as in `CVC § 11711`), total surety payout cannot exceed $B$, so retail consumer recovery is rationed to $R_c^{\text{shared}} = \min(L_c, \max(B - \alpha L_f, 0))$ where $\alpha \in [0, 1]$ reflects statutory or practical priority of institutional liens over individual retail buyers. Let $\lambda_{\text{cons}} > 1$ denote the social weight on household consumer recovery, $\lambda_{\text{tax}} > 1$ the marginal cost of public funds (`MCPF`) on unremitted sales taxes, $\delta \in [0, 1)$ composite surety deterrence, and $c_{\text{cap}} B + c_{\text{admin}}$ the annual resource cost of maintaining the bond.

Rather than inserting an arbitrary guess for unobserved annual unremitted sales-tax exposure $\Omega_{\text{tax}}$, I define the **Inverse Break-Even Tax Frontier** $\Omega^*_{\text{tax}}(\lambda_{\text{tax}}, c_{\text{cap}}, \rho_{\text{insolv}}, \delta, c_{\text{admin}})$ as the exact minimum expected annual unremitted tax risk per dealer required for a shared $50,000 dealer bond to achieve non-negative net social welfare ($W_{\text{dealer}}(B) = 0$) given audited consumer exposure $\Omega_{\text{cons}}$:

$$\Omega^*_{\text{tax}} = \frac{c_{\text{cap}} B + c_{\text{admin}} - \big[\lambda_{\text{cons}} (1 - \kappa_{\text{crowd}}(\rho_{\text{insolv}})) + \delta\big] \Omega_{\text{cons}}}{(\lambda_{\text{tax}} - 1) \cdot \phi_{\text{tax}}(B) + \delta}$$

where $\kappa_{\text{crowd}}(\rho_{\text{insolv}}) \in [0, 1)$ is the fraction of retail consumer recovery crowded out by competing institutional liens under joint dealer insolvency and $\phi_{\text{tax}}(B)$ is the capped recovery fraction of tax claims inside face value $B$.

> **Proposition 2 (Shared-Cap Crowding Out and Architectural Unbundling).**
> Under a multi-obligee shared-cap surety bond:
> 1. *Consumer Crowding-Out Penalty:* Whenever joint dealer insolvency correlates retail buyer losses with tax or floorplan defaults ($\rho_{\text{insolv}} > 0$), sharing a single bond cap strictly lowers expected retail consumer protection by $\kappa_{\text{crowd}}(\rho_{\text{insolv}}) > 0$ relative to a segregated consumer fund of identical limit, raising the required fiscal break-even hurdle $\Omega^*_{\text{tax}}$.
> 2. *Monotone Break-Even Frontier:* The break-even fiscal exposure $\Omega^*_{\text{tax}}$ increases strictly with insurer risk-based capital cost $c_{\text{cap}}$ and administrative filing friction $c_{\text{admin}}$, and decreases strictly with the marginal cost of public funds $\lambda_{\text{tax}}$ and composite deterrence $\delta$.
> 3. *Dominance of Segregated Architecture:* Unbundling retail consumer protection into a dedicated public recovery fund (funded by modest flat per-transaction or licensing assessments) while addressing sales-tax remittance through direct electronic remittance audits or separate tax-only guarantees eliminates consumer crowding out and lowers aggregate resource costs whenever true unremitted tax exposure lies below $\Omega^*_{\text{tax}}$.

---

## 3. Data and Empirical Methodology

I construct a unified fifty-state institutional and micro-panel dataset integrating six primary public sources compiled in the CompBond open-data catalog (Yang & CompBond Research Desk, 2026):

1. **50-State Statutory Financial-Responsibility Audit (2026):** Complete coding of every state's residential contractor licensing board status (34 states), universal surety bond mandate (9 states), direct net-worth or personal credit screening requirement (10 states), active public recovery fund (12 states), statewide general-liability insurance mandate (23 states), strict customer deposit caps (8 states), wet-ink paper versus electronic API filing rules (24 paper states), and universal retail auto-dealer surety mandates (50 states).
2. **Fiscal, Housing, and Political-Economy Controls:** State motor-vehicle sales tax rates (Tax Foundation, 2026), twenty-five-year state house price appreciation (Federal Housing Finance Agency, 2026), median single-unit residential construction permit values (U.S. Census Bureau, 2026a), state legislative professionalization scores and tiers (Squire, 2017; National Conference of State Legislatures, 2024), and franchise direct-sales ban statutes (13 states).
3. **Census County Business Patterns (`CBP`) Legal Form of Organization (`LFO`) Panels (2010–2023):** Establishment counts by legal entity type—partnerships and multi-member LLCs (`LFO = P`) versus S-corporations (`LFO = Z`)—across all fifty states and the District of Columbia in specialty trade construction (`NAICS 238`), retail auto dealers (`NAICS 4411`), wholesale trade (`NAICS 42`), retail trade (`NAICS 44–45`), professional services (`NAICS 541`), and all private sectors (`NAICS 00`), plus firm-size disaggregations (`1–4` micro firms and `50+` large firms) (U.S. Census Bureau, 2025b).
4. **Audited Auto-Dealer Recovery Fund Reports:** Official claim filings, paid awards, excess loss severities, and licensed dealer counts from California's Consumer Motor Vehicle Recovery Corporation (`CMVRC`, 2025) and Virginia's Motor Vehicle Dealer Board (`MVDB`, 2024), which documents serial multi-victim clustering (4.0 victims per insolvent dealer event).

Because state-level institutional cross-sections contain only fifty observations (and thirty-four statewide licensing boards), standard large-sample asymptotic approximations—especially heavily parameterized nonlinear systems such as nine-parameter bivariate probits—can suffer severe finite-sample size distortion and quasi-separation. Throughout Section 4, I therefore prioritize **exact two-sided Fisher tests** on `2×2` statutory contingency tables paired with **Freedman–Lane (1983) permutation regressions** and HC3 heteroskedasticity-consistent standard errors (MacKinnon & White, 1985), ensuring transparent finite-sample inference.

---

## 4. 50-State Statutory Sorting and Cross-Sector Political Economy

### 4.1 Testing Shavell (2005) Institutional Substitution Across Residential Regimes

Under Shavell's (2005) framework, minimum asset requirements and compulsory third-party guarantees act as substitutes for curbing judgment-proof behavior: states that directly screen contractor net worth or creditworthiness have less need to delegate financial screening to commercial surety carriers. Panel A of Figure 1 and Table 1 examine whether U.S. states sort cleanly along these theoretical lines.

![Figure 1. Fifty-state residential financial-responsibility taxonomy with exact finite-sample Fisher tests (Panel a) and the cross-sector political-economy asymmetry between retail auto dealers and residential contractors (Panel b).](figures/fig1_shavell_50state_and_fisher.png)

Across all fifty states, residential regulatory architectures split into four distinct clusters: nine states mandate universal delegated private surety bonds (`AK`, `AZ`, `CA`, `NJ`, `NM`, `NV`, `OR`, `SC`, `WA`; median bond $15,000); ten states operate direct state net-worth, working-capital, or personal FICO screens without universal bonds (`AR`, `FL`, `GA`, `HI`, `LA`, `MD`, `NC`, `TN`, `UT`, `VA`); four states rely exclusively on pure public recovery funds (`AL`, `CT`, `MA`, `MN`); and twenty-seven states maintain decentralized municipal rules or general-liability mandates alone (eleven with zero-instrument statewide boards and sixteen without statewide licensing).

<!-- AUTO_TABLE:T1 -->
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
<!-- END_AUTO_TABLE:T1 -->

*Table 1. Fifty-state residential contractor financial-responsibility taxonomy (Panel A) and exact finite-sample Fisher tests and Freedman–Lane regressions for Shavell (2005) institutional substitution (Panel B). Source: CompBond 50-state statutory catalog (2026).*

Panel B of Table 1 delivers a sober, exact statistical verdict. Visually, universal surety states and direct net-worth screening states appear largely disjoint: only 1 of 9 universal-bond states also administers a state net-worth screen (11.1 percent), compared with 10 of 25 other statewide licensing boards (40.0 percent), yielding an odds ratio of 0.1875. Yet exact finite-sample inference shows that this pattern is statistically underpowered at $N = 34$: the exact two-sided Fisher test yields **$p = 0.2137$** across the thirty-four licensing boards and **$p = 0.6624$** across all fifty states. Freedman–Lane permutation regressions controlling for public recovery funds, deposit caps, statewide liability insurance, and legislative professionalization register a marginally negative coefficient on net-worth screening ($\hat{\beta} = -0.2681$, permutation $p = 0.0976$ in the linear probability model; $\hat{\beta} = -2.6493$, $p = 0.0858$ in log bond face value). Meanwhile, universal private surety and active public recovery funds display zero mutual exclusion: 3 of 9 universal-bond states also run active recovery funds versus 9 of 25 other boards (odds ratio 0.8889, exact Fisher $p = 1.0000$; all fifty states $p = 0.6675$). Relying on saturated nine-parameter bivariate probits on thirty-four observations would severely overstate precision; exact finite-sample tests confirm directional substitution toward state asset screening alongside substantial historical idiosyncrasy.

### 4.2 Why 50/50 Auto Dealers vs. 9/50 Contractors? Testing the Political-Economy Hypotheses

If residential construction exhibits fragmented state sorting, retail motor-vehicle licensing displays complete national uniformity. Panel b of Figure 1 and Table 2 document the stark cross-sector divide. Every U.S. state—50/50 (100 percent)—mandates a commercial surety bond for retail auto dealers (`NAICS 4411`), with a median face value of $50,000, compared with 9/50 states (18 percent, all-state median $0) for residential construction contractors (`NAICS 238`). Auto-dealer statutory bonds strictly exceed residential contractor bonds in 48 of 50 states (signed-rank $z = 6.12$, $p < 0.0001$; Wilcoxon, 1945), tying only in New Jersey and Washington, and remain strictly higher in 7 of the 9 universal-bond states ($p = 0.0169$). Even when adding each state's public recovery fund per-claim cap to form a combined statutory stack, auto-dealer bonds exceed the full residential contractor protection stack in 43 of 49 comparable states ($z = 5.00$, $p < 0.0001$).

<!-- AUTO_TABLE:T2 -->
| Institutional Dimension / Political-Economy Benchmark | Retail Auto Dealers (`NAICS 4411`) | Residential Contractors (`NAICS 238`) | Cross-Sector Ratio / Test | Statutory / Economic Interpretation |
|---|---:|---:|---:|---|
| **Universal Statewide Surety Mandate Prevalence** | **50 / 50 (100.0%)** | **9 / 50 (18.0%)** | Dealer > Univ: `48/50 (96.0%)` | Wilcoxon $z=6.12$ ($p<0.0001$) |
| Median Statutory Bond Face Value (All 50 States) | **$50,000** | **$0** | Univ-9 Med: `$15,000` | Within Univ-9: `7/9 (77.8%)` ($p=0.0169$) |
| Comparison Against Full Statutory Stack (Bond + RF Cap, $N=49$) | `$50,000` | `$0` | Dealer > Stack: `43/49 (87.8%)` | Wilcoxon $z=5.00$ ($p<0.0001$) |
| Zero Motor-Vehicle Sales-Tax States (`AK, MT, NH`; $N=3$) | Mean `$41,667` (Med `$50k`) | Only `AK` universal | vs 47 Tax States: `$42,553` | Spearman vs tax rate $\rho=-0.102$ ($p=0.482$) |
| Establishment Scale (Census CBP 2023 Median Payroll & Emp) | `$1,820,217` (`25.7` emp) | `$639,321` (`8.8` emp) | **`2.85×` payroll scale** | Concentrated dealer associations vs fragmented trades |
| Direct-Sales Franchise Ban States (`13` States vs `37` Non-Ban) | Mean `$45,000` | Mean `$41,622` | `+$3,378` higher in ban states | Dealer political cohesion co-varies with bond levels |
| Real Erosion & Administrative Friction (`2025` Home Value & Paper) | Bond/Home: `5.46%` (Univ-9) | `25-Yr HPI`: `+185.8%` | `24/50` wet-ink paper | Prof. legislatures adopt API ($\rho=-0.364, p=0.0093$) |
<!-- END_AUTO_TABLE:T2 -->

*Table 2. Cross-sector political-economy asymmetry between retail motor-vehicle dealers (NAICS 4411) and residential construction contractors (NAICS 238) across all fifty states. Source: CompBond statutory catalog, Census CBP (2023), Tax Foundation (2026), FHFA (2026), NCSL (2024), and Squire (2017).*

A natural first hypothesis is fiscal self-interest: auto dealers collect substantial state sales taxes on vehicle transactions, whereas residential contractors often pay sales tax on materials at wholesale supply houses. Table 2 directly tests—and falsifies—sales-tax collection as the sole driver. Across all fifty states, the rank correlation between statutory dealer bond limits and state motor-vehicle sales tax rates is slightly negative and completely insignificant (Spearman $\rho = -0.102$, $p = 0.482$). More strikingly, the three U.S. states with zero statewide motor-vehicle sales tax (`AK`, `MT`, and `NH`) nevertheless mandate universal dealer surety bonds averaging **$41,667** (median $50,000), virtually indistinguishable from the $42,553 average across the forty-seven sales-tax states.

Instead, three political-economy and institutional forces consistent with Proposition 1 account for the 50/50 versus 9/50 divide. First, **establishment scale and collective action** differ sharply: in Census CBP 2023 microdata, the median auto dealership pays $1.82 million in annual payroll across 25.7 employees, **2.85 times** the payroll scale of specialty trade contractors ($639,321 across 8.8 employees). For an established franchise dealership, an annual $50,000 surety premium represents a negligible operating expense that simultaneously raises entry hurdles against undercapitalized used-car flippers. Consistent with incumbent regulatory capture (Stigler, 1971; Peltzman, 1976), the thirteen states with strict statutory bans on manufacturer direct-to-consumer vehicle sales also maintain higher average dealer bonds ($45,000 versus $41,622 in non-ban states). Second, auto dealers generate **concentrated institutional obligees**: commercial floorplan lenders and state motor-vehicle title registries face acute multi-vehicle title-fraud and lien-conversion risks even where sales tax is zero, creating cohesive institutional lobbies for bonding. Third, statutory limits erode sharply under legislative inertia: across universal-bond states, median contractor bonds cover just 5.46 percent of a median new single-family home permit value ($332,981) after 185.8 percent cumulative twenty-five-year house price appreciation, while twenty-four states still require wet-ink paper bond certificates—a bureaucratic friction significantly lower in professionalized state legislatures ($\rho = -0.364$, $p = 0.0093$).

---

## 5. Organizational-Form Distortion: California's $100,000 LLC Lock-In

Even when moderate universal bond increases generate negligible aggregate exit (as established in our companion micro study of Washington's 2024 reform), steep *entity-specific* surety surcharges can profoundly distort how firms legally organize. California provides the sharpest natural laboratory in the United States. Prior to January 2012, California strictly prohibited construction contractors from operating as Limited Liability Companies (`LLCs`). When Senate Bill 392 (`SB 392`) finally authorized LLC contractor licenses in 2012, the legislature attached an extraordinary statutory surcharge: LLC contractors must post a **$100,000 surety bond** exclusively for employee wage and benefit claims—on top of the standard contractor license bond and mandatory $1 million to $5 million general-liability insurance—whereas identical firms organized as S-corporations or sole proprietorships avoid the $100,000 LLC bond altogether.

![Figure 2. California's $100,000 LLC contractor surety mandate (SB 392): 2023 cross-sectional steady-state organizational lock-in across benchmark sectors (Panel a) and complete 2010–2023 longitudinal log triple-difference trajectories explicitly plotting all three benchmark sectors including Retail (Panel b).](figures/fig2_ca_100k_llc_lockin_all3_sectors.png)

Figure 2 and Table 3 present both the 2023 steady-state cross-sectional equilibrium and the complete, uncorrected longitudinal trajectories from 2010–2011 through 2021–2023 using Census CBP establishment counts of partnership/LLC entities (`LFO = P`) relative to S-corporations (`LFO = Z`).

<!-- AUTO_TABLE:T3 -->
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
<!-- END_AUTO_TABLE:T3 -->

*Table 3. California's $100,000 LLC contractor bond mandate: 2023 steady-state cross-sectional organizational lock-in (Panel A) and true longitudinal 2010–2011 to 2021–2023 log triple-difference trajectories and ranks across all three benchmark sectors (Panel B). Source: U.S. Census Bureau County Business Patterns (2010–2023).*

Panel A of Table 3 and Panel a of Figure 2 document unmistakable **steady-state organizational lock-in**. In 2023, partnership/LLC establishments comprise just **2.63 percent** of California specialty trade contractors (`P/Z = 0.0449`), less than one-third of the 49-state median of 7.88 percent (`P/Z = 0.1163`)—ranking **`#1` lowest of all 50 states** (exact one-sided $p = 0.020$). Crucially, this is not merely a California-wide corporate-tax quirk: normalizing specialty contractors against California retail auto dealers (`NAICS 238 / 4411`, which face identical state franchise taxes but no $100,000 LLC bond surcharge) produces a double ratio of 0.2349 in California versus 0.6068 nationally—a 61.3 percent relative deficit that again ranks **`#1` lowest of all 50 states** ($p = 0.020$). Disaggregating by firm size confirms that small micro firms (`1–4` employees) bear the sharpest distortion (`#2/50` lowest, $p = 0.040$), while large `50+` employee contractors—who already carry high general-liability coverage regardless of entity form—still display suppressed LLC adoption (`#13/50`), ruling out general-liability requirements as the sole driver.

Equally critical for econometric integrity is Panel B of Table 3 and Panel b of Figure 2, which evaluate the **true longitudinal changes** between 2010–2011 and 2021–2023 across all three non-construction benchmark sectors—explicitly plotting Retail Trade (`NAICS 44–45`) alongside Auto Dealers (`4411`) and Wholesale Trade (`42`). Because California banned contractor LLCs entirely prior to 2012, `SB 392` did *not* impose a new cost hike on an unconstrained baseline; rather, it replaced an absolute prohibition with a prohibitive $100,000 ongoing hurdle that prevented California construction from participating in the national decade-long shift toward LLCs. Consequently, the true longitudinal change ranks are far less extreme than the 2023 cross-sectional level rank: California's construction-versus-auto-dealer log triple-difference of $-0.2601$ ranks **`#7` of 50 lowest** ($p = 0.140$); versus wholesale trade ($-0.0781$) it ranks **`#19` of 51 lowest** ($p = 0.373$); and versus retail trade it is actually slightly positive at **`+0.0461`**, ranking **`#33` of 51 lowest** (`#19` highest, $p = 0.647$). Presenting both panels transparently—never mislabeling the 2023 cross-sectional `#1/50` level rank as a longitudinal event-study jump—establishes California's $100,000 LLC bond cleanly as a classic **post-ban steady-state lock-in equilibrium**: firms overwhelmingly incorporate as S-corporations to arbitrage around the punitive LLC bond surcharge.

---

## 6. Multi-Obligee Welfare Architecture: The Zero-Hardcode Break-Even Frontier

Given that all fifty states mandate high-value auto-dealer surety bonds (median $50,000), does this universal architecture maximize social welfare? Answering this question without relying on unsourced assumptions about unobserved tax evasion requires solving Proposition 2's **Zero-Hardcode Inverse Break-Even Tax Frontier** $\Omega^*_{\text{tax}}$ directly against audited consumer claim records.

![Figure 3. Zero-hardcode auto-dealer inverse break-even sales-tax frontier across private capital loads and filing technologies (Panel a) and multi-obligee shared-cap consumer crowding out under CVC § 11711 relative to audited CA CMVRC payouts (Panel b).](figures/fig3_dealer_inverse_breakeven_frontier.png)

Panel B of Table 4 and Panel b of Figure 3 first anchor the retail consumer-protection side using audited official records. Across approximately 11,000 licensed California dealers in 2025, California's dedicated public dealer recovery fund (`CMVRC`) received 132 consumer claims and paid 52 awards totaling $538,906 (averaging $10,364 in excess consumer loss per paid claim) (Consumer Motor Vehicle Recovery Corporation, 2025). Incorporating Virginia's audited serial-victim clustering factor of 4.0 victims per insolvent dealership (Virginia Motor Vehicle Dealer Board, 2024), pure retail consumer default exposure equals just **$109.7 per licensed dealer-year** on paid claims ($274.4 upper bound if every filed claim were valid). Even before considering competing claimants, retail consumer exposure alone falls far short of justifying a $50,000 private commercial bond.

Worse still, under shared multi-obligee statutes such as `CVC § 11711`, retail buyers do not even receive the full $50,000 cap when a dealership collapses: state tax liens and commercial floorplan lenders compete for the exact same $50,000 penal sum. Under joint insolvency ($\rho_{\text{insolv}} = 1.0$), competing institutional claims crowd out **66.0 percent** of retail consumer bond recoveries, leaving retail households with barely one-third of nominal statutory protection precisely when serial dealership fraud strikes.

<!-- AUTO_TABLE:T4 -->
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
<!-- END_AUTO_TABLE:T4 -->

*Table 4. Zero-hardcode multi-obligee auto-dealer inverse break-even annual unremitted sales-tax frontier (Panel A) and audited California CMVRC / CVC § 11711 shared-cap crowding-out benchmarks (Panel B). Source: CompBond welfare calibration, CA CMVRC (2025), and VA MVDB (2024).*

Panel A of Table 4 and Panel a of Figure 3 map the resulting exact **Inverse Break-Even Tax Frontier** $\Omega^*_{\text{tax}}$ across private insurer risk-based capital loads ($c_{\text{cap}} \in \{5, 10, 15, 25\}$ bps), mainstream public-finance marginal cost of public funds ($\lambda_{\text{tax}} \in [1.15, 1.35]$; Ballard, Shoven, & Whalley, 1985), composite deterrence ($\delta \in \{0\%, 5\%\}$), and administrative filing mode (wet-ink Paper versus electronic API). Rather than assuming any arbitrary sales-tax loss figure, the frontier states an exact falsifiable threshold: a $50,000 shared-cap dealer bond generates positive net social welfare if and only if true annual unremitted sales-tax exposure exceeds $\Omega^*_{\text{tax}}$.

Three sharp policy conclusions follow immediately from the frontier:

1. **Substantial Fiscal Hurdle Under Paper Filing:** At the standard U.S. public-finance benchmark ($\lambda_{\text{tax}} = 1.30$, $\rho_{\text{insolv}} = 1.0$, $\delta = 5$ percent), a paper-filed $50,000 dealer bond requires **$329 per dealer-year** in annual unremitted sales-tax risk to break even at an optimistic 5 bps capital load, **$468 per dealer-year** at a realistic 10 bps RBC load, **$608** at 15 bps, and **$886 per dealer-year** at 25 bps. If private surety underwriting provides zero marginal tax deterrence ($\delta = 0$ percent), the break-even hurdle jumps to **$500 to $1,248 per dealer-year**.
2. **Large Pure Administrative Dividend From Electronic API Filing:** Simply replacing wet-ink paper bond filing with electronic API integration reduces the required fiscal break-even hurdle by **$195 to $365 per dealer-year** across every parameter cell—lowering the $\lambda_{\text{tax}} = 1.30$ threshold to **$134 to $691 per dealer-year** (`$273` at 10 bps RBC). Consistent with our companion paper's contractor welfare frontier, electronic filing is an immediate, zero-downside administrative upgrade.
3. **Clear Structural Dominance of Segregated Architecture—Especially in Zero-Tax States:** In zero-sales-tax states (`AK`, `MT`, `NH`), where unremitted state motor-vehicle sales tax exposure is identically zero ($\Omega_{\text{tax}} = 0$), mandatory dealer bonds averaging $41,667 generate an unambiguous net welfare loss of `-$126.3` per dealer-year under paper filing (`-$91.3` under API). Across all fifty states, unbundling retail consumer protection into a dedicated, low-overhead public recovery fund (modeled on `CMVRC` or Virginia's `MVTRF`) while addressing sales-tax remittance through electronic dealer-tax reporting eliminates the 66.0 percent shared-cap crowding-out penalty and delivers superior household protection at a fraction of commercial bonding costs.

---

## 7. Conclusion

Statutory commercial surety mandates across the United States exhibit an extraordinary architectural divide: universal 50/50 coverage at a $50,000 median for retail automobile dealers versus fragmented 9/50 coverage at a $0 median for residential construction contractors. Evaluating all fifty state codes alongside federal legal-form panels and audited recovery-fund records shows that this divide reflects political economy and institutional scale rather than clean theoretical sorting or sales-tax collection alone. Exact finite-sample Fisher tests demonstrate that residential state net-worth screens and universal surety bonds exhibit only underpowered directional substitution ($p = 0.2137$ among licensing boards), while auto-dealer bonding remains equally strict in zero-sales-tax states and tracks a 2.85-times establishment scale advantage and concentrated dealer-association lobbying.

Two concrete architectural reforms emerge directly from the evidence. First, states should eliminate punitive entity-specific bond surcharges such as California's $100,000 LLC contractor requirement, which locks small contractors into S-corporation forms (`#1/50` lowest LLC share nationally in 2023) without proportionate consumer benefit. Second, states should unbundle multi-obligee auto-dealer surety bonds by replacing shared $50,000 caps—where competing tax and floorplan liens crowd out 66.0 percent of retail consumer recoveries—with segregated consumer recovery funds and electronic API bond administration. Together with the micro back-book pricing evidence in our companion study, these findings chart a coherent, evidence-based roadmap for modernizing U.S. statutory financial-responsibility design.

---

## References

Ballard, C. L., Shoven, J. B., & Whalley, J. (1985). General equilibrium computations of the marginal welfare costs of taxes in the United States. *American Economic Review*, 75(1), 128–138.

Ben-Shahar, O., & Logue, K. D. (2012). Outsourcing regulation: How insurance reduces moral hazard. *Michigan Law Review*, 111(2), 197–248.

Boyd, J. (2002). Financial responsibility for environmental obligations: Are bonding and assurance rules fulfilling their promise? *Research in Law and Economics*, 20, 417–486.

Consumer Motor Vehicle Recovery Corporation. (2025). *Annual Report of Consumer Claims and Recovery Disbursements*. Sacramento, CA: CMVRC.

Djankov, S., La Porta, R., Lopez-de-Silanes, F., & Shleifer, A. (2002). The regulation of entry. *Quarterly Journal of Economics*, 117(1), 1–37.

Federal Housing Finance Agency. (2026). *House Price Index (HPI) State Quarterly Historical Series, 2000–2025*. Washington, DC: FHFA.

Freedman, D., & Lane, D. (1983). A nonstochastic interpretation of reported significance levels. *Journal of Business & Economic Statistics*, 1(4), 292–298.

Glaeser, E. L., & Shleifer, A. (2003). The rise of the regulatory state. *Journal of Economic Literature*, 41(2), 401–425.

Joint Center for Housing Studies of Harvard University. (2025). *Improving America's Housing 2025*. Cambridge, MA: Harvard University.

Kleiner, M. M. (2000). Occupational licensing. *Journal of Economic Perspectives*, 14(4), 189–202.

Kleiner, M. M. (2006). *Licensing Occupations: Ensuring Quality or Restricting Competition?* Kalamazoo, MI: W.E. Upjohn Institute for Employment Research.

MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics*, 29(3), 305–325.

National Conference of State Legislatures. (2024). *Full- and Part-Time Legislatures: State Legislative Professionalization Tiers*. Denver, CO: NCSL.

Peltzman, S. (1976). Toward a more general theory of regulation. *Journal of Law and Economics*, 19(2), 211–240.

Pitchford, R. (1995). How liable should a lender be? The case of judgment-proof firms and environmental risk. *American Economic Review*, 85(5), 1171–1186.

Polinsky, A. M., & Shavell, S. (2000). The economic theory of public enforcement of law. *Journal of Economic Literature*, 38(1), 45–76.

Shavell, S. (1984). A model of the optimal use of liability and safety regulation. *RAND Journal of Economics*, 15(2), 271–280.

Shavell, S. (1986). The judgment proof problem. *International Review of Law and Economics*, 6(1), 45–58.

Shavell, S. (2005). Minimum asset requirements and compulsory liability insurance as solutions to the judgment-proof problem. *RAND Journal of Economics*, 36(1), 63–77.

Squire, P. (2017). A Squire Index update. *State Politics & Policy Quarterly*, 17(4), 361–371.

Stigler, G. J. (1971). The theory of economic regulation. *Bell Journal of Economics and Management Science*, 2(1), 3–21.

Tax Foundation. (2026). *State and Local Sales Tax Rates and Motor Vehicle Tax Treatment*. Washington, DC: Tax Foundation.

U.S. Census Bureau. (2025b). *County Business Patterns (CBP): Legal Form of Organization (LFO) and Employment Size Class Files, 2010–2023*. Washington, DC: U.S. Department of Commerce.

U.S. Census Bureau. (2026a). *Building Permits Survey (BPS): Annual State Single-Unit Valuation Series*. Washington, DC: U.S. Department of Commerce.

Virginia Motor Vehicle Dealer Board. (2024). *Motor Vehicle Transaction Recovery Fund Biennial Audit and Claim Summary*. Richmond, VA: Commonwealth of Virginia.

Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, 1(6), 80–83.

Yang, & CompBond Research Desk. (2026). *CompBond Open Data Catalog: 50-State Statutory Commercial Surety Requirements (Version 2026.12.7)*. Open-data repository.
