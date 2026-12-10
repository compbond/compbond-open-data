# Delegated Screening vs. Insurance Market Inertia: Evidence from Mandatory Commercial Surety Bonds

**Author:** Shuo Yang (CompBond Research Program)
**JEL Classification:** G22, L51, K23, D43, H42, C21
**Keywords:** Delegated Underwriting, Commercial Surety Bonds, Insurance Market Inertia, Fuzzy Regression Discontinuity, Statutory Litigation Barriers, Sufficient-Statistics Welfare
**Date:** December 2026

---

## Abstract

Mandatory commercial surety bonds delegate contractor screening to private insurers, yet whether higher limits deter risky firms or disturb insurance market inertia remains poorly understood. Exploiting Washington's July 2024 2.5-times bond increase across 161,602 contractors and 177,416 active bonds along predetermined biennial renewals, I evaluate incumbent exit, entrant licensing, carrier switching, and procedural welfare on the same cutoff. Incumbent non-renewal shows no large aggregate contraction (linear ITT $-0.20$ pp, quadratic $+1.92$ pp; zero-drift two-year cohort $+0.32$ and $+0.40$ pp), with inconclusive conduct and a Washington specialty-share shift mirrored in neighboring Oregon. By contrast, organic cross-carrier switching jumps sharply ($+5.21$ to $+5.57$ percentage points at renewal; $+9.71$ full cycle; $+4.83$ dropping Liberty Mutual), persisting above the $10,000 credit threshold and flowing toward active new-entrant channels. Calibrated welfare analysis proves Washington's Superior Court claim barrier destroys welfare even under 100 percent fee-shifting (−$9.56/firm-yr), favoring administrative adjudication (+$25 to +$30/firm-yr).

---

## 1. Introduction

Governments routinely require small service providers to post third-party financial guarantees before serving households. Because small contractors are frequently judgment-proof against large project defaults, classical law-and-economics theory predicts that mandatory asset rules or surety bonds screen out undercapitalized entrants and compensate injured consumers (Shavell, 1984a, 1984b, 1986, 2005; Polinsky & Shavell, 2000; Pitchford, 1995; Boyd, 2002). Unlike public recovery funds, commercial surety bonds delegate underwriting to private insurers (Ben-Shahar & Logue, 2012; Boomhower, 2019), prompting legislatures to periodically raise statutory limits.

Mandatory surety markets, however, depart sharply from frictionless screening models. For prime-credit contractors who comprise most licensees, annual premiums are tiny relative to operating profit, limiting exit deterrence outside the subprime tail. Meanwhile, industrial-organization research shows that policyholders exhibit persistent renewal inertia exploited via dynamic lock-in and invest-then-harvest pricing (Handel, 2013; Ericson, 2014; Honka, 2014; Einav, Finkelstein, & Cullen, 2010; Einav & Finkelstein, 2011). When a statutory hike multiplies limits across existing books, amplified bill dispersion can jolt inertial firms into switching insurers—triggering frictional churn distinct from risk-based exit screening.

I distinguish delegated screening from insurance market inertia using Washington State's Second Substitute House Bill 1534 (2SHB 1534), effective July 1, 2024, which multiplied mandatory contractor surety limits by 2.5 times—from $12,000 to $30,000 for general contractors and $6,000 to $15,000 for specialty contractors—strictly upon each incumbent's predetermined biennial renewal anniversary. Linking all 161,602 Washington contractors to 177,416 active bonds, alongside 56,605 Oregon records, four-state federal panels, and audited recovery-fund schedules, yields four findings.

First, on the **extensive margin**, higher statutory limits produce **no large aggregate incumbent contraction**, though micro confidence intervals admit modest subprime-tail exit. Leading with reduced-form intent-to-treat (ITT) estimates and full-cycle compliance scaling—and isolating a predetermined zero-drift two-year cohort free of odd-year expiration drift—incumbent non-renewal exhibits no statistically significant jump in linear or quadratic RD-DiD ($N_{2024} = 24,683$; zero-drift two-year cohort $N_{2024} = 8,104$), disciplinary conduct is inconclusive, and auxiliary four-state QCEW panels confirm flat aggregate establishments ($-0.0022$, $p = 0.852$). Among brand-new entrants, total registrations rebound in Year 2, while an apples-to-apples **Oregon CCB cross-state placebo** reveals a matching $+2.23$ percentage-point rise in neighboring Oregon's specialty share (cross-state DiD $+0.26$ pp, $p = 0.745$), demonstrating that Washington's $+2.25$ pp shift reflects the shared 2024–2025 Pacific Northwest housing cycle rather than pure regulatory scope arbitrage.

Second, on the exact same predetermined July 1 cutoff, **organic cross-carrier switching surges vertically**. Excluding all four non-surviving/run-off books (Hartford, Crum & Forster, Great American, and AmTrust/Wesco) and reporting **Pure 2024 Local-Linear RD** alongside **cohort-year-FE RD-DiD** as co-primary estimators, matched-window complier switching ($N_{2024} = 10,510$) jumps **$+5.21$ percentage points** (Pure 2024) and **$+5.57$ percentage points** (RD-DiD), rising to **$+9.71$ percentage points** over the full cycle against an untreated electrical placebo null ($+0.08$ pp). The surge persists in zero-overlap donuts ($+5.92$ pp), unrestricted all-carrier samples ($+6.44$ pp), unconditional joint-outcome 2SLS ($+5.38$ pp), and after dropping Liberty Mutual ($+4.83$ pp, $p = 0.014$), though bootstrap Lee (2009) bounds remain marginal under active-registry censoring (RD-DiD one-sided $p = 0.093$; Pure 2024 $p = 0.212$).

Third, mechanism tests rule out mechanical supply-side artifacts while candidly bounding what quantity registries can separate without insurer rate manuals. Switching persists among already credit-scored general contractors ($+7.44$ pp), 95.42 percent of 30,276 staying upgrades retain identical bond numbers via one-page riders, all eight balanced surviving national NAIC groups experience positive switching surges (mean $+10.22$ pp, Wilcoxon $p = 0.0078$) including captive-agency State Farm ($+12.87$ pp LL), and one-step off-diagonal PPML gravity flows (Santos Silva & Tenreyro, 2006) with exact cluster jackknife inference (MacKinnon, Nielsen, & Webb, 2023) show switchers track 7,166 disjoint new entrants unit-elastically ($\hat{\beta}_{\text{NE}} = +0.904$, $F(2, 11) = 0.95$, $p = 0.416$). Without filed rate schedules, however, filed percentage-rate rigidity with back-book harvesting remains observationally equivalent to heterogeneous carrier risk-pricing slopes, and veteran-versus-novice LATE differences are noisy ($p = 0.76$).

Fourth, a sufficient-statistics welfare audit (Einav, Finkelstein, & Cullen, 2010; Chetty, 2009; Hendren, 2013) integrates both regulatory design and switching friction. Washington's $12,000-to-$30,000 hike requires 2.2 to 22.3 percent incremental default screening to break even at 10–25 bps—before accounting for Type-I exclusion of solvent contractors (Kleiner & Soltas, 2023) or real policy-induced switching friction ($0.56–$1.94/firm-year amortized; $2.79–$9.71/firm one-time). Most sharply, a closed-form **Fee-Shifting Asymmetry Theorem** proves that Washington's Superior Court bond-claim prerequisite (`RCW 18.27.040(3)`) collapses private surety to −$19.15/firm-year and that **pure prevailing-party fee-shifting (`RCW 18.27.040(6)`) remains strictly welfare-destroying (−$9.56/firm-year) even at 100 percent recovery**—lagging frictionless pretrial settlement by exactly $\theta C_{\text{litig}}$ ($15.30/firm-year) and pulling socially wasteful small claims into court. Replacing judicial barriers with administrative adjudication (+$25 to +$30/firm-year) therefore strictly dominates statutory limit hikes.

This study contributes to empirical insurance inertia (Akerlof, 1970; Handel, 2013; Ericson, 2014; Honka, 2014; Finkelstein & Poterba, 2004; Cohen & Siegelman, 2010), switching-cost competition (Farrell & Klemperer, 2007), delegated enforcement and occupational licensing (Boomhower, 2019; Davis, 2015; Muehlenbachs, 2015; Kleiner, 2000, 2006; Kleiner & Soltas, 2023; Blair & Chung, 2019; Farronato et al., 2024), and sufficient-statistics public economics (Chetty, 2009; Einav, Finkelstein, & Cullen, 2010), leaving cross-state political economy to a companion paper.

---

## 2. Institutional Setting and Administrative Microdata

### 2.1 National Regulatory Context and Washington's 2SHB 1534

Across U.S. states, residential contractor financial responsibility spans four architectures summarized in Online Appendix Table A2 Panel C (Yang & CompBond Research Desk, 2026): thirty-four states operate statewide licensing boards, yet only nine—concentrated along the West Coast and Southwest—mandate universal private surety bonds (median $15,000), whereas ten rely on state net-worth/credit screens, four operate pure public recovery funds, and twenty-seven rely on local rules or general liability insurance alone.

Under Washington's `RCW 18.27`, general and specialty contractors register with the Department of Labor & Industries (L&I) and renew biennially on their original registration anniversary. After two decades at $12,000 (general) and $6,000 (specialty), 2SHB 1534 (Washington State Legislature, 2023) multiplied both limits by 2.5 times—to $30,000 and $15,000—effective July 1, 2024, binding incumbents strictly on their next scheduled biennial renewal on or after July 1, 2024.

Unlike liability insurance, a surety bond is a three-party credit guarantee retaining full insurer indemnity against the contractor. Automated credit scoring governs small bonds, with deeper underwriting above $10,000 and $25,000: upgrading from $12,000 to $30,000 adds roughly $180–$270/year for prime contractors (under 0.08 percent of small-firm revenue) versus $900–$2,700 for subprime firms, while $6,000 specialty bonds sit on $100 minimum-premium floors (rising ~1.5 times to $150 at $15,000). Procedurally, `RCW 18.27.040(3)` bars administrative claims with L&I, requiring injured homeowners to sue both contractor and surety in Superior Court, subject to prevailing-party fee-shifting under `RCW 18.27.040(6)`.

### 2.2 Administrative Microdata and Registry Structure

I combine five public administrative datasets spanning 2019–2026 (endpoints and variable crosswalks appear in Online Appendix Table A2 Panel C). First, I link the complete Washington L&I contractor registration universe (161,602 active, expired, and suspended firms) to the active bond registry (177,416 bonds carrying effective dates, penal sums, NAIC parent groups, and bond numbers; Washington State Department of Labor & Industries, 2026). A live status audit confirms 166,500 active, 10,732 reinstated, and 184 pending/conditional records, with **zero expired and zero suspended bonds**—directly governing our co-primary Pure 2024 RD and selection-bound design. Matching yields 148,967 biennial renewals (2021–2024), 30,276 staying upgrades, and 60 months of new entrants.

Second, I link untruncated disciplinary suspension histories and bond-impairment flags across all 161,602 firms. Third, I use untreated electrical contractors (`RCW 19.28`, $4,000 bond) as an internal placebo and purge plumbing contractors (`RCW 18.106`), whose separate July 2023 statute (SB 6170) creates a confounded $+4.13$ pp exit jump ($p = 0.0036$; Table 1 Panel A). Fourth, I incorporate 56,605 Oregon Construction Contractors Board records (Oregon Construction Contractors Board, 2025, 2026) as a cross-state entrant and carrier-exit benchmark, California enforcement audits (Contractors State License Board, 2020, 2025), and audited recovery-fund schedules from Maryland, Virginia, and Minnesota (Maryland Home Improvement Commission, 2024; Virginia Department of Professional and Occupational Regulation, 2024; Minnesota Department of Labor and Industry, 2025). Fifth, I assemble fifty-state BLS QCEW, BLS BED, and Census Nonemployer Statistics panels plus 76 contiguous border-county pairs (U.S. Bureau of Labor Statistics, 2026a, 2026b; U.S. Census Bureau, 2026).

<!-- AUTO_TABLE:T1 -->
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
<!-- END_AUTO_TABLE:T1 -->

*Table 1. Washington 2SHB 1534 institutional parameters and sample construction (Panel A) alongside predetermined-anniversary RD validity, active-renewer alignment, odd-year expiration drift, and December 2026 active-registry renewal-echo diagnostics (Panel B). The 50-state national regime taxonomy and API crosswalk appear in Online Appendix Table A2 Panel C. Source: Washington L&I administrative registries (2021–2026).*

---

## 3. Conceptual Framework: Switching Friction and Procedural Welfare

### 3.1 Dynamic Selection, Filed Percentage-Rate Rigidity, and Observational Equivalence

Consider contractors $i$ earning operating profit $\Pi_i > 0$ with default risk $\theta_i \in (0, 1)$ and conditional consumer harm $L \sim F_L$. Each firm posts statutory bond $B > 0$ from one of $J \ge 2$ insurers observing credit signal $s_i$ (automated scoring threshold $B_{\text{cliff}}$ at $10,000), incurring net expected indemnity loss $c_{\text{loss}}(s_i, B) = (1 - \rho)\theta(s_i)\mathbb{E}[\min(L, B)]$ ($\rho \in [0, 1)$ subrogation recovery), capital cost $c_{\text{cap}} B$, and filing cost $f_0$. Under state rate manuals, insurers quote annual premiums via a **rate-per-$1,000 percentage markup schedule** $m_j(t; B)$ across vintage tiers:

$$p_j(B, s_i, t) = c_{\text{loss}}(s_i, B) + c_{\text{cap}} B + f_0 + m_j(t; B) B$$

Carriers price incoming shoppers competitively ($m_1 = \min_{k \ne j} m_k(1; B)$) while leaving older cohorts on legacy tiers ($m_j(t; B) > m_1$), creating an annual dollar spread $\Delta P_j(B, t) = B \cdot \Delta m_j(t; B)$ above minimum-premium floors ($100 on $6,000 specialty bonds).

Firms hold persistent switching-cost types $\kappa_i \in \{\kappa_L, \kappa_H\}$ ($\kappa_L < \kappa_H$, initial shopper share $\pi_1 \in (0, 1)$) and draw i.i.d. per-period attention shocks $\varepsilon_{it} \sim F_{\varepsilon}$ with smooth, **strictly log-concave density $f_{\varepsilon} > 0$** (Bagnoli & Bergstrom, 2005). Under billing salience $\phi_{\text{sal}} \in (0, 1]$, firms perceive dollar savings $x = \phi_{\text{sal}} B \Delta m_j$, switch if $\kappa_i - \varepsilon_{it} \le x$ ($q_L(x) > q_H(x) > 0$), and exit if $\min_k p_k(B, s_i, 1) > \Pi_i$. Faster attrition of shoppers ($\kappa_L$) lowers the surviving shopper share monotonically by Bayes' Rule:

$$\pi_{t+1} = \frac{\pi_t \big(1 - q_L(x_t)\big)}{\pi_t \big(1 - q_L(x_t)\big) + (1 - \pi_t)\big(1 - q_H(x_t)\big)} < \pi_t$$

Strict log-concavity of $F_{\varepsilon}$ ensures cohort switching hazard $h_t(x)$ increases in $\pi_t$, making harvesting log-profit $\ln \Pi_t(m_j) = \ln(m_j B) + \ln R_t(\phi_{\text{sal}} B(m_j - m_1))$ strictly supermodular in $(m_j, -\pi_t)$. By Edlin and Shannon (1998), optimal harvesting markups $m_j^{\ast}(t; B)$ rise with tenure without requiring profit concavity, while invest-then-harvest Bellman competition drives entry markups downward subject to statutory rate-adequacy floors ($m_1 \ge 0$; e.g., Washington's `RCW 48.19.020`, banning inadequate below-cost filings; Farrell & Klemperer, 2007; Ericson, 2014; full proofs in Online Appendix A.1).

Critically, writing harvesting profit in dollar-spread coordinates $x = \phi_{\text{sal}} B(m_j - m_1)$ yields $\Pi_t(x; B) = (m_1 B + x / \phi_{\text{sal}}) R_t(x)$, whose global log cross-partial is:

$$\frac{\partial^2 \ln \Pi_t(x; B)}{\partial x \, \partial B} = -\frac{m_1 / \phi_{\text{sal}}}{\big(m_1 B + x / \phi_{\text{sal}}\big)^2} \le 0 \quad \iff \quad m_1 \ge 0$$

Under statutory rate adequacy ($m_1 \ge 0$), Edlin and Shannon (1998) imply free repricing yields $\Delta S_t \le 0$ globally; positive switching surges ($\Delta S_t > 0$) under homogeneous loss costs therefore require short-run **filed percentage-rate rigidity**, where $B_0 \to \gamma B_0$ scales dollar spreads mechanically while silent bulk blanket riders ($\phi_{\text{sal}}^{\text{blanket}} < 1$) dampen salience.

> **Proposition 1 (Dynamic Selection and Filed Percentage-Rate Awakening).**
> Under $B_0 \to \gamma B_0$ ($\gamma > 1$) with persistent types $\kappa_L < \kappa_H$, strictly log-concave shocks, and statutory rate adequacy $m_1 \ge 0$ (`RCW 48.19.020`; proofs in Online Appendix A.1): (i) prime-contractor exit is negligible when incremental premiums are small relative to $\Pi_i$; (ii) optimal harvesting markups rise with tenure while baseline churn declines under selection dominance; (iii) free repricing satisfies global submodularity ($\Delta S_t \le 0$), whereas short-run filed percentage-rate rigidity yields $\Delta S_t > 0$; and (iv) switching persists above $B_{\text{cliff}}$ ($10,000), stayers use same-number riders, and awakened switchers flow toward active acquisition channels.

**Remark on Observational Equivalence Without Rate Filings.** Equation (1) assumes homogeneous marginal loss pricing $c_{\text{loss}}(s_i, B)$ across insurers. In practice, surety carriers also differ in credit-tier underwriting slopes across $12,000-to-$30,000 tiers: if insurer-specific loss schedules $c_{\text{loss},j}(s_i, B)$ fan out proportionally with $B$, a 2.5-times hike amplifies quote dispersion even under flexible competitive pricing ($m_j(t) \equiv m_1$). Because public registries omit individual premiums, **back-book harvesting under filed percentage-rate rigidity and heterogeneous carrier risk-pricing slopes are observationally equivalent in quantity data**. Our mechanism analysis therefore concentrates on what administrative microdata decisively separates—ruling out pure $10,000 credit cliffs, cancel-and-rewrite paperwork, single-carrier exits, and pure broker book-rolling—while tracing destination channels.

### 3.2 Sufficient-Statistics Welfare and the Fee-Shifting Asymmetry Theorem

Extending Einav, Finkelstein, and Cullen (2010) and Chetty (2009), define net consumer transfer utility from coverage layer $[a, b]$—paying $\text{Pay}_{a,b}(L) = \max(0, \min(L, b) - a)$—when injured homeowners face upfront filing barrier $C_{\text{eff}} \ge 0$, social litigation resource cost $C_{\text{soc}} \ge 0$, and claim-adjustment load $\kappa \in \{\kappa_{\text{adj}}, \kappa_{\text{rf}}\}$:

$$V(a, b; \kappa, C_{\text{eff}}, C_{\text{soc}}) = \mathbb{E}\Big[\mathbf{1}\big[\text{Pay}_{a,b}(L) > C_{\text{eff}}\big] \cdot \Big((\lambda_{\text{cons}} - 1 - \kappa)\,\text{Pay}_{a,b}(L) - \lambda_{\text{cons}} C_{\text{eff}} - (C_{\text{soc}} - C_{\text{eff}})\Big)\Big]$$

Here $\lambda_{\text{cons}} \ge 1$ weights uninsured household catastrophe losses relative to contractor compliance costs (Hendren, 2013; Chetty's 2009 CRRA benchmark yields $[1.38, 2.37]$, bracketing our $[1.25, 2.00]$ sensitivity around $\lambda_{\text{cons}} = 1.75$, $\kappa_{\text{adj}} = 0.25$, $\kappa_{\text{rf}} = 0.10$), while insurer subrogation $\rho$ cancels as an intra-sector transfer. Separating extensive screening ($\delta_{\text{ext}}$ at $S(B) = \mathbf{1}[B \ge B_{\text{cliff}}]$, direct cost $\psi = 0.25$) from intensive incremental screening ($\Delta\delta$) and public-layer moral hazard $m_{\text{pub}}(B, C_{\text{RF}}) = \eta_{\text{mh}}\mathbf{1}[C_{\text{RF}} > B]\mathbb{E}[\text{Pay}_{B, C_{\text{RF}}}(L)]/\mathbb{E}[L]$ ($\eta_{\text{mh}} = 0.15$) gives $\theta = \theta_0\max(0.05, 1 - S(B)\delta + m_{\text{pub}})$ and $W_{\text{screen}} = [S(B)(\lambda_{\text{cons}} - \psi)\delta - \lambda_{\text{cons}} m_{\text{pub}}]\theta_0\mathbb{E}[L]$.

Under continuous "Until Canceled" bonds, private overhead decomposes into turnover-annualized issuance, recurring servicing, capital load, and Kleiner–Soltas (2023) Type-I false exclusion: $C_{\text{uw}}(B) = [\tau_{\text{turn}}(f_{\text{file}} + c_{\text{pull}} S(B)) + f_{\text{serv}}]\mathbf{1}[B > 0] + c_{\text{cap}} B + C_{\text{excl}} S(B)$ ($\tau_{\text{turn}} = 0.20$, $f_{\text{file}}$ of $10 API vs. $45 paper, $c_{\text{pull}}$ of $5, $f_{\text{serv}}$ of $12/yr stress-tested to symmetric $5/yr), while public-fund overhead is $C_{\text{RF}}(B, C_{\text{RF}}) = [f_{\text{rf}} + c_{\text{rf,cap}}(C_{\text{RF}} - B)]\mathbf{1}[C_{\text{RF}} > B]$ ($f_{\text{rf}}$ of $5, 5 bps). Net utilitarian social welfare per firm-year relative to no mandate is:

$$W(B, C_{\text{RF}}) = W_{\text{screen}} + \theta \cdot \Big[V(0, B; \kappa_{\text{adj}}, C_{\text{eff}}^{\text{bond}}, C_{\text{soc}}^{\text{bond}}) + V(B, C_{\text{RF}}; \kappa_{\text{rf}}, C_{\text{litig}}^{\text{RF}}, C_{\text{litig}}^{\text{RF}})\Big] - C_{\text{uw}}(B) - C_{\text{RF}}(B, C_{\text{RF}})$$

Now compare two legal mechanisms governing Washington's Superior Court bond-claim prerequisite (`RCW 18.27.040(3)`, real court resource cost $C_{\text{litig}} > 0$): **pretrial settlement** ($\phi_{\text{settle}} = \phi \in (0, 1]$), which eliminates real litigation waste so $C_{\text{eff}}^{\text{bond}} = C_{\text{soc}}^{\text{bond}} = (1 - \phi) C_{\text{litig}}$, versus **pure prevailing-party fee-shifting** under `RCW 18.27.040(6)` ($\phi_{\text{shift}} = \phi$), which lowers the homeowner's upfront barrier to $C_{\text{eff}}^{\text{bond}} = (1 - \phi) C_{\text{litig}}$ while leaving full court resource waste $C_{\text{soc}}^{\text{bond}} = C_{\text{litig}}$ intact. Because both regimes induce identical filing indicators $\mathbf{1}[\text{Pay}_{0,B}(L) > (1 - \phi) C_{\text{litig}}]$ and identical consumer barrier costs $-\lambda_{\text{cons}}(1 - \phi) C_{\text{litig}}$, subtracting Equation (5) under pure fee-shifting from pretrial settlement yields an exact closed-form welfare wedge:

$$W_{\text{settle}}(\phi) - W_{\text{shift}}(\phi) \equiv \theta \cdot \phi C_{\text{litig}} \cdot \Pr\big(\text{Pay}_{0,B}(L) > (1 - \phi) C_{\text{litig}}\big) > 0$$

> **Proposition 2 (Symmetric Procedural Dominance and Prevailing-Party Fee-Shifting Asymmetry).**
> Under Equation (4), Equation (5), and Equation (6) (proofs in Online Appendix A.2):
> 1. *Exact Fee-Shifting Wedge and Necessary Failure Criterion:* For every $\phi \in (0, 1]$, pretrial settlement strictly dominates pure fee-shifting by Equation (6). At full 100 percent fee recovery ($\phi = 1$), every positive claim files ($\Pr = 1$) and $W_{\text{settle}}(1) = W_{\text{admin}}$, so pure fee-shifting remains strictly welfare-destroying ($W_{\text{shift}}(1) = W_{\text{admin}} - \theta C_{\text{litig}} < 0$) if and only if expected court deadweight exceeds frictionless administrative surety welfare ($\theta C_{\text{litig}} > W_{\text{admin}}$; on Minnesota's 0.34 percent benchmark, $15.30 > $5.74, locking `RCW 18.27.040(6)` at −$9.56/firm-year).
> 2. *Small-Claim Over-Litigation Mechanism:* Raising pure fee-shifting $\phi$ draws marginal claims at $\text{Pay}_{0,B}(L) = (1 - \phi) C_{\text{litig}}$ into court where homeowner private net surplus is zero, generating strictly negative social surplus $-\kappa_{\text{adj}}(1 - \phi) C_{\text{litig}} - C_{\text{litig}} < 0$ on every newly litigated marginal claim.
> 3. *Symmetric Court Collapse & Conditional Active-Choice (Handel, 2013):* Judicial hurdles ($2,500 or higher) collapse both private bonds and public funds below zero unless administrative adjudication or high pretrial settlement ($\phi_{\text{settle}} \ge 79\%$) removes court waste; meanwhile, renewal-notice price comparisons improve welfare conditionally because commercial surety is individually risk-rated.

**Litigation-Economics Boundaries on Proposition 2.** Three institutional caveats sharpen rather than weaken this result (Shavell, 1982; Bebchuk, 1984; Spier, 2007). First, statutory fee-shifting is not an orthogonal, costless substitute for administrative adjudication; in bargaining games it can rescue welfare *only indirectly* by deterring insurer delay and inducing high endogenous pretrial settlement ($\phi_{\text{settle}}(\phi_{\text{shift}}) \ge 79\%$), whereas every unresolved dispute entering Superior Court—or optimistic small claim induced under asymmetric information—preserves full court deadweight and generates strictly negative marginal surplus. Second, `RCW 18.27.040(6)` applies solely to residential homeowner suits on a *two-way* prevailing-party basis, while `RCW 18.27.040(4)` strictly caps the surety's aggregate liability—damages plus attorney fees combined—at the statutory penal sum $B$, and Washington Supreme Court precedent (*Cosmopolitan Engineering Group, Inc. v. Ondeo Degremont, Inc.*, 159 Wn.2d 292, 149 P.3d 666, 2006) holds that subsection `(6)` fees attach solely to actions against the bond and do not authorize direct statutory fee recovery against the contractor personally absent a separate contract clause; for risk-averse homeowners facing trial uncertainty ($p < 1$) or bond-limit defaults ($L \ge B$), adverse fee exposure, principal crowd-out against the bond, and the absence of personal statutory fee recourse *raise* rather than eliminate the effective filing hurdle. Third, although default judgments or simplified procedures can reduce legal costs below $5,000 on very small disputes ($C_{\text{litig}}(L)$), Superior Court attorney and filing fees still exceed streamlined administrative adjudication (Maryland OAH) by an order of magnitude on routine residential defects.

---

## 4. Micro Evidence from Washington's 2SHB 1534

### 4.1 Identification Strategy and Four Administrative Data Audits

Let $Z_i = \text{Anniversary}_i - \text{July 1, 2024}$ measure each incumbent's predetermined biennial renewal anniversary in days relative to July 1, 2024. Because Washington's active bond registry omits expired and suspended accounts, I report **Pure 2024 Local-Linear RD** alongside **pooled 2021–2024 Fuzzy RD-DiD** with cohort-year fixed effects $\alpha_t$ (Imbens & Lemieux, 2008; Lee & Lemieux, 2010) as co-primary estimators:

$$Y_{it} = \alpha_t + \gamma_1 \mathbf{1}[Z_i \ge 0] + \gamma_2 Z_i + \gamma_3 Z_i \mathbf{1}[Z_i \ge 0] + \mathbf{1}[t = 2024]\Big(\tau_{\text{ITT}} \mathbf{1}[Z_i \ge 0] + \beta_1 Z_i + \beta_2 Z_i \mathbf{1}[Z_i \ge 0]\Big) + \varepsilon_{it}$$

where $Y_{it}$ is contractor non-renewal (Outcome 1) or organic cross-NAIC switching (Outcome 2), with standard errors clustered on calendar renewal day (Lee & Card, 2008). Four structural audits discipline identification:

1. **Outcome-Matched First Stages and Exclusion Check:** Because non-renewal responds to whether renewing in 2024 requires the higher bond over the renewal cycle, I lead Exit with **Reduced-Form ITT** and **Full-Cycle Compliance-Scaled Two-Sample Wald** measured strictly on active renewers (full-cycle first stage $+42.6$ pp linear, $F = 546$; $+34.0$ pp quadratic, $F = 152$; tight-FS cross-checks in Online Appendix Table A3). For **Switching**, $Y_{it}$ and statutory upgrade $D_{it}$ are measured on identical matched renewers inside identical issuance windows (`[anniversary − 45d, +15d]` primary tight; `[anniversary − 90d, +120d]` full cycle) via **Exact Single-Sample 2SLS**. Among autumn renewers ($z \in [+45, +120]$), the 816 firms (`26.4%`) upgraded off-window exhibit only **0.49 percent** tight-window switching—matching unupgraded firms (`0.27%`) versus `16.67%` among tight-upgraded firms—and dropping all four blanket-rider carriers preserves the tight RD-DiD LATE (**$+5.28$ pp**, SE 2.14, $p = 0.0137$).
2. **Anniversary Alignment and Zero-Drift Two-Year Cohort:** Constructing $Z_i$ from original registration dates prevents manipulation, yet past lapses shift older firms off their original even-year schedule. Table 1 Panel B reports both margins: anniversary alignment within $\pm 15$ days averages **51.5 percent** across all 24,683 scheduled firms (`72.7%` two-year novices to `36.5%` ten-plus-year veterans) and **42.6 percent** among the 18,053 active renewers (`53.0%` to `35.3%`), meaning RD compliers disproportionately represent uninterrupted incumbents. Among non-renewed 2024 accounts, odd-year expiration drift steps up across July 1 from **5.1 to 11.3 percent** overall (`12.4%` to `27.9%` in ten-plus-year firms), whereas the predetermined **two-year first-renewal cohort** ($N_{2024} = 8,104$) exhibits **strictly 0.0 percent drift** on both sides.
3. **December 2026 Renewal Echo and Zero-Overlap Donuts:** Because left-side 2024 firms ($Z_i < 0$) subsequently hit their own 2.5-times hike in Spring 2026 before snapshot capture, Table 1 Panel B verifies flat active-bond linkage across all eight 30-day bins (`73.2%–75.8%`), while flagging caution around strict Lee (2009) monotonicity. Every main switching table also reports **true zero-overlap donuts** (`Donut ±15d`, `±10d`; Barreca et al., 2011) eliminating physical straddling for $Z_i \in [-15, -1]$.
4. **Density Continuity and Honest Nonparametric Bounds:** Heaping-free Cattaneo, Jansson, and Ma (2020) tests confirm zero sorting ($h = 60$d $t = -0.481$, $p = 0.6308$; dropping July 1 & 4 $p = 0.9347$), corroborating McCrary (2008), while `h = 90`d ($p = 0.076$) mirrors spring seasonality already stronger in 2021–2023 ($p = 0.026$; Table A3 Panel C). All five predetermined covariates ($p \ge 0.051$) and pre-window linkage (`99.03%`, $p = 0.315$) are smooth. Year-FE-residualized Calonico, Cattaneo, and Titiunik (2014) robust LATEs and Armstrong and Kolesár (2018) / Kolesár and Rothe (2018) Anderson–Rubin honest intervals provide curvature-robust cross-checks.

### 4.2 Dual-Outcome Fuzzy RD Results: Incumbent Exit vs. Carrier Switching

Figure 1 plots both outcomes on identical $[-120, +120]$-day axes with 14-day binned 95 percent CIs and exact year-FE fits from Equation (7), paired with Table 2's symmetric six-column regression panels.

![Figure 1. Same-cutoff dual-outcome Fuzzy RD-DiD around Washington's July 1, 2024 2.5× surety bond hike ([−120, +120] days, 14-day binned 95 percent CIs). Panel a overlays quadratic (solid) and linear (dashed) non-renewal fits (N_2024 = 24,683) alongside full-cycle (+42.5 pp) and tight (+51.8 / +54.9 pp) compliance first stages. Panel b plots matched tight-window organic switching (N_2024 = 10,510) across RD-DiD (+5.57 pp), Pure 2024 (+5.21 pp), Donut ±15d (+5.92 pp), Drop Liberty (+4.83 pp), and electrical controls (+0.08 pp).](figures/fig1_wa_dual_rd_binned.png)

Panel A of Table 2 shows **no large aggregate incumbent contraction**. Across all 24,683 pure construction renewals, linear $\pm 120$-day RD-DiD yields ITT **$-0.20$ pp** (SE 1.49, $p = 0.894$) and Full-Cycle Wald **$-0.47$ pp** (SE 3.51, CI $[-7.35, +6.41]$; Column 1). Because spring-to-autumn curvature in 2021–2023 ($N = 69,685$) induces a spurious $+1.68$ pp linear step ($p = 0.024$) that vanishes under quadratic ($p = 2$) polynomials ($-0.43$, $p = 0.692$) or $\pm 60$d linear windows ($-0.14$, $p = 0.896$; Online Appendix Table A3 Panel C), matched quadratic RD-DiD lifts ITT to **$+1.92$ pp** (SE 2.24, $p = 0.392$; Full-Cycle Wald **$+5.64$ pp**, SE 6.61, CI $[-7.31, +18.59]$; Column 2), tracking Pure 2024 linear RD (ITT $+1.48$, Wald $+3.49$, CI $[-2.39, +9.37]$; Column 3).

Columns (4)–(6) isolate the predetermined **zero-drift two-year cohort** ($N_{2024} = 8,104$; 0.0 percent odd-year drift; full-cycle first stage $+56.5$ pp, $F = 551$). Both linear and quadratic RD-DiD estimates center squarely near zero: linear ITT **$+0.32$ pp** (SE 2.42, Wald $+0.57$, CI $[-7.82, +8.96]$) and quadratic ITT **$+0.40$ pp** (SE 3.54, Wald $+0.77$, CI $[-12.49, +14.04]$). Using strictly symmetric linear ($p = 1$) polynomials across both Pure 2024 specifications, Column (6) yields a borderline two-year Pure 2024 ITT of $+3.39$ pp ($p = 0.093$; Wald $+6.00$, $p = 0.094$). Online Appendix Table A3 Panel C shows directly why: in 2021–2023 baseline years *without* any bond hike, linear $\pm 120$-day two-year exit exhibits positive seasonal steps (`2021: +3.18`, $p = 0.174$; `2022: +0.08`, $p = 0.975$; **`2023: +5.33`**, $p = 0.025$), which RD-DiD removes cleanly to $+0.32$ pp (and quadratic Pure 2024 is $+2.50$, Wald $+4.81$, $p = 0.369$; Table A3 Panel B). All twenty exit specifications across Table 2A and Table A3 confirm no large contraction, while admitting modest subprime-tail exit inside micro confidence intervals.

<!-- AUTO_TABLE:T2 -->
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
<!-- END_AUTO_TABLE:T2 -->

*Table 2. Washington 2SHB 1534 dual-outcome Fuzzy RD around July 1, 2024. Panel A reports Incumbent Non-Renewal (Reduced-Form ITT and active-renewer Full-Cycle Wald) across all renewals (Columns 1–3) and the zero-drift two-year cohort (Columns 4–6; symmetric p = 1 Pure 2024 in Columns 3 and 6). Panel B reports Organic Cross-NAIC Switching (excluding Hartford, Crum & Forster, Great American, and AmTrust/Wesco) via exact single-sample 2SLS with day-clustered SEs and 1,000-draw bootstrap Lee (2009) bounds. Source: Washington L&I registries (2021–2026).*

Panel B of Table 2 and Figure 1b deliver the sharp contrast. Excluding all four non-surviving/run-off books (Hartford, Crum & Forster, Great American, and AmTrust/Wesco; $N_{2024} = 10,510$), matched tight-window organic cross-carrier switching jumps vertically under both co-primary estimators: **$+5.21$ pp** in Pure 2024 RD (SE 1.65, $p = 0.0016$; Column 1) and **$+5.57$ pp** in RD-DiD (SE 1.85, $p = 0.0026$; Column 2), strengthening inside zero-overlap **Donut $\pm 15$d** (**$+5.92$ pp**, SE 1.91, $p = 0.0020$; Column 3; Pure 2024 Donut $+5.67$, $p = 0.0008$; `Donut ±10d` $+6.79$, $p = 0.0002$). Across the full renewal cycle ($N_{2024} = 10,479$), delayed shopping lifts complier switching to **$+9.71$ pp** in RD-DiD (SE 3.00, $p = 0.0012$; Column 4; Pure 2024 $+7.34$, $p = 0.0065$). Across all sixteen bandwidth-by-kernel cells ($\pm 120$ to $\pm 45$ days, Uniform/Triangular; Online Appendix Table A3 Panel A), switching LATEs span $+4.31$ to $+7.45$ pp (nine significant at $p < 0.05$, twelve at $p < 0.10$), against a clean null among untreated electrical contractors ($+0.08$ pp, $p = 0.954$).

Three censoring checks bound active-registry selection candidly (Table 2 Panel B Columns 5–6; Online Appendix Figure A2b). First, retaining *all* insurers ($N_{2024} = 13,354$) yields a Pure 2024 LATE of **$+6.44$ pp** ($p = 0.0008$; Column 5), confirming exclusion of run-off books does not manufacture the 2024 jump. Second, unconditional joint-outcome 2SLS across all 24,683 scheduled renewals yields **$+5.38$ pp** ($p = 0.0033$; Column 6). Third, sharp binary Lee (2009) bounds span $[+5.29, +8.68]$ pp in RD-DiD (fixed-$q$ Imbens and Manski (2004) 95 percent CI $[+2.24, +11.73]$) and $[+5.05, +5.22]$ in Pure 2024 ($\Delta P_{\text{in}} = +0.04$ pp, $p = 0.979$), yet 1,000-draw day-clustered bootstraps propagating $\hat{q}$ sampling noise are **marginal** (RD-DiD 90.7 percent $> 0$, one-sided $p = 0.093$, $p_5 = -1.77$, zero-crossing $\Delta P_{\text{in}}^{\ast} = +1.37$ pp; Pure 2024 78.8 percent $> 0$, $p = 0.212$). Year-FE Fuzzy CCT ($+4.26$, $p = 0.185$) and Anderson–Rubin intervals ($[-2.40, +14.55]$ at $h = 60$d) are wider on the pooled sample—and non-donut narrow triangular windows attenuate (`±60d` Triangular $+5.30$, $p = 0.198$)—for a direct mechanical reason: because the matched renewal window `[anniversary − 45d, +15d]` physically straddles July 1 on days $z \in [-15, -1]$ (where upgrade rates already climb to 18.0 percent across all active renewers and 21.0 percent inside the organic switching sample, tilting the `[-14, -1]` bin in Figure 1b up to $+1.8$ pp), non-donut triangular, CCT, and AR60 kernels place maximum weight ($w \approx 0.85$–$0.98$) directly on partially treated cross-cutoff days, attenuating point estimates and inflating curvature $\hat{M}_Y$. Removing the `[-15, +14]` overlap via true zero-overlap `Donut ±15d` restores statistical significance across **all six** `{120, 90, 60} × {Uniform, Triangular}` bandwidth-kernel cells ($F = 90$–692, $p = 0.002$–0.039; seven of eight across $\pm 45$d), lifting `±60d` Triangular from $+5.30$ to **$+9.46$ pp** (SE 4.04, $p = 0.019$; Online Appendix Table A3 Panel A), while ten-plus-year veterans clear *both* non-donut CCT ($+12.28$, $p = 0.029$) and AR60 ($[+0.90, +38.55]$; Table A3 Panel B).

### 4.3 Complier Stakes-Scaling Benchmarks

Comparing complier LATEs against a frictionless 2.5-times stakes-scaling counterfactual exposes deep residual inertia. Off clean 2021–2023 baselines (2.92 percent tight; 4.84 percent full cycle), the $+5.57$ tight and $+9.71$ full-cycle LATEs raise complier switching to 8.49 and 14.55 percent—capturing **28.5 percent** (tight, $z_1 = 1.37\,\sigma$) to **47.4 percent** (full cycle, $z_1 = 1.06\,\sigma$) of frictionless scaling while leaving over half of potential switching latent.

### 4.4 New-Entrant Extensive Margin and the Oregon CCB Cross-State Placebo

Table 3 Panel A evaluates Washington's 60-month new-entrant registry (`2021-07`–`2026-06`, calendar-month FE, Newey–West $L = 3$). Relative to electrical entrants, total construction entry shows no permanent drop ($\ln(\text{CC}_{\text{tot}}/\text{EC}_{\text{ctrl}}) = -0.0952$, $p = 0.110$; detrended $-0.0703$, $p = 0.495$), with a Year-1 dip ($-0.154$) rebounding in Year 2 ($-0.037$, $p = 0.644$). Within Washington alone, general entries dip $-15.3$ percent in July 2024 while specialty volume holds flat ($+0.0039$), lifting Washington's single-state specialty share by **$+2.25$ pp** ($p < 0.0001$).

<!-- AUTO_TABLE:T3 -->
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
<!-- END_AUTO_TABLE:T3 -->

*Table 3. Washington new-entrant extensive margin (Panel A; 60-month and 48-month windows, calendar-month FE, Newey–West L = 3 SEs) and cross-state Oregon CCB entrant placebo (Panel B; 18 quarters 2022 Q1–2026 Q2, quarter-of-year FE, HC1 SEs, apples-to-apples active-only comparison). Source: Washington L&I and Oregon CCB registries (2021–2026).*

Crucially, however, Table 3 Panel B and Figure 4b (bottom) test this shift against an apples-to-apples **Oregon CCB cross-state placebo** (`2022 Q1–2026 Q2`, quarter-of-year FE). Oregon shares the Pacific Northwest housing cycle but raised *both* residential general and specialty bonds symmetrically by only $5,000 in January 2024 without widening the tier wedge. Matching active licenses, Washington's active specialty share steps up $+2.49$ pp ($p = 0.0006$), yet **Oregon's active residential specialty share simultaneously steps up $+2.23$ pp** (13.72 to 15.94 percent, SE 0.59, $p = 0.0023$), with Oregon general entries dropping $-17.1$ percent alongside Washington's $-22.5$ percent. The **cross-state DiD (`WA − OR`) is null: $+0.26$ pp** (SE 0.79, $p = 0.745$; detrended $-0.60$, $p = 0.671$), corroborated by zero reallocation in Washington QCEW stocks (DiD $-0.0034$, RI $p = 0.915$). Single-state licensing shifts thus largely reflect the shared regional mortgage-rate cycle rather than statutory scope arbitrage.

---

## 5. Mechanisms, Carrier Flows, and Auxiliary Macro Consistency

### 5.1 Tenure Anatomy and Within-Carrier Controls

Under Proposition 1, dynamic selection ($\pi_t \downarrow$) predicts lower yet strictly positive baseline churn among veteran incumbents alongside strong relative awakening. Figure 2a and Table 4 Panel A report tight-window ITTs, first stages, 2SLS LATEs, and origin-carrier-FE LATEs across four tenure bins ($N_{2024} = 10,510$).

![Figure 2. Mechanism tests dissecting tenure dynamics, credit-tier separation, and administrative riders. Panel a plots matched tight-window 2SLS switching LATEs and 95 percent CIs across firm-tenure bins for all renewers and unbroken-cycle continuous incumbents alongside already credit-scored 10+ year general contractors ($12k→$30k). Panel b displays the direct bond-number rider retention audit across 30,276 staying upgrades at all twelve surviving Washington carriers together with general (G) versus specialty (S) upgrade switching rates.](figures/fig2_ericson_tenure_and_rider_mechanism.png)

Clean 2021–2023 tight baseline switching falls nearly two-thirds from 4.63 percent among two-year novices to 1.62 percent among ten-plus-year veterans, while staying strictly positive. Ten-plus-year veterans ($N_{2024} = 4,304$) jump **$+8.87$ pp** (SE 2.95, $p = 0.0027$; **3.01$\times$ baseline**; full cycle $+13.66$, $p = 0.0053$), lead in Pure 2024 ITT ($+4.21$, SE 1.19 vs. $+3.56$, SE 2.45), survive origin-carrier fixed effects (**$+8.54$ pp**, SE 2.96, $p = 0.0038$) and dropping Liberty Mutual (**$+8.27$ pp**, $p = 0.0185$), and clear both Year-FE CCT ($+12.28$, $p = 0.029$) and AR60 honest bounds ($[+0.90, +38.55]$). Candidly, however, because veteran first-stage compliance is lower (44.0 vs. 73.7 percent), the veteran-minus-novice LATE gap (**$+1.46$ pp, $p = 0.76$**) is statistically insignificant, and while unbroken-cycle veterans show a sharp tight jump ($+13.10$, $p = 0.0106$), Online Appendix Table A1 Panel C confirms their full-cycle baseline matches offset firms (`3.11%` vs. `3.02%`, `1.03×`) with non-monotonic full-cycle LATEs. Veteran awakening is therefore clearest in relative multiples (`3.01×`) and nonparametric stability rather than a separated monotonic slope.

<!-- AUTO_TABLE:T4 -->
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
<!-- END_AUTO_TABLE:T4 -->

*Table 4. Mechanism tests for firm-tenure switching gradients (Panel A: tight-window ITT, first stage, 2SLS LATE, origin-carrier FE LATE, and 10+ vs. 2-year test) and alternative-mechanism exclusions plus untruncated disciplinary conduct (Panel B: credit-tier separation, 30,276-bond rider audit, captive-agency State Farm, Drop Liberty Mutual + all run-off books, and 540-day suspensions and legal bond impairments). Source: Washington L&I administrative registries (2021–2026).*

### 5.2 Ruling Out Credit Cliffs, Rewrite Friction, Broker Rolling, and Single-Carrier Artifacts

Table 4 Panel B, Figure 2b, and Figure 3a eliminate four mechanical supply-side alternatives cleanly:

1. **Above the $10,000 Credit-Scoring Cliff:** General contractors ($12,000 to $30,000)—already credit-scored pre-2024—jump **$+6.16$ pp** overall ($p = 0.0083$) and **$+7.44$ pp** among ten-plus-year veterans ($N_{2024} = 3,097$, $p = 0.0271$; full cycle $+10.64$), indistinguishable from threshold-crossing specialty contractors ($+13.03$, $p = 0.0561$; 10+ diff $p = 0.46$; overall diff $p = 0.54$).
2. **Seamless One-Page Riders Across 30,276 Stayers:** Across all **30,276 staying upgrades** at Washington's twelve surviving carriers (Figure 2b), **95.42 percent** retain their exact existing bond number via a routine rider (over 92.6 percent at eleven of twelve carriers; $r_{\text{LL}} = +0.068$, $r_{\text{Sw}} = -0.210$), ruling out universal cancel-and-rewrite paperwork friction.
3. **Market-Wide Breadth Across All 8 Surviving NAIC Groups, Captive State Farm, & Drop-Liberty Check:** Figure 3a displays pre- versus post-reform two-year switching across all eight balanced surviving national NAIC groups (pre-2022 veterans): **all 8 of 8 groups** exhibit positive electrical-adjusted DiDs spanning $+2.17$ to $+17.95$ pp (mean **$+10.22$ pp**, SE 1.91, $p = 0.0011$; exact signed-rank $p = 0.0078$; Wilcoxon, 1945). Crucially, **State Farm Group**—an exclusive captive-agency network barring external broker commissions—jumps $+10.69$ pp in the veteran panel ($+12.87$ pp LL, SE 6.55, $p = 0.0508$; 97.1 percent same-ID riders), ruling out pure independent-broker book-rolling. Moreover, **dropping Liberty Mutual (`0111`) alongside all four run-off books** ($N_{2024} = 9,516$; Table 4B) preserves a tight switching jump of **$+4.83$ pp** in RD-DiD (SE 1.97, $p = 0.0142$, CI $[+0.97, +8.69]$) and **$+4.58$ pp** in Pure 2024 RD (SE 1.79, $p = 0.0104$), refuting any single-carrier Liberty artifact.
4. **Exogenous Carrier Exits and Out-of-Sample Blanket Riders:** Figure 3b (bottom) isolates the late-2025 Crum & Forster MGA exit synchronously across Washington construction (`15.0% → 0.6%`), untreated trades (`6.6% → 0.5%`), and fresh Oregon cohorts (`1.63% → 0.00%`). Online Appendix Table A1 Panel B documents additional run-off waves at **Great American (`0084`, 62.0 percent switching in 2024 vs. 12.1 percent in 2023)** and **AmTrust/Wesco (`2538`, 66.8 percent in 2021)**, all excluded from our organic RD sample. Testing whether July 1 automatic blanket riders dampened shopping using strictly out-of-sample `z ∈ [+121, +183]` classification (Table A1 Panel D) yields the negative sign predicted by Proposition 1 yet remains imprecise under carrier clustering (Abadie, Athey, Imbens, & Wooldridge, 2023) and exact permutation RI (Top-4 DDD $-2.38$, RI $p = 0.461$; continuous $-3.11$, RI $p = 0.547$; Major-2 $G_1 = 2$ RI-only per MacKinnon & Webb, 2018: $-4.76$, two-sided RI $p = 0.291$).

![Figure 3. Paired pre- versus post-reform veteran switching across all eight balanced surviving national NAIC groups (Panel a; 8/8 positive EC-adjusted DiDs, mean +10.22 pp, Wilcoxon p = 0.0078, highlighting captive State Farm +10.69 pp and Drop-Liberty +4.83 pp) alongside one-step 132-cell off-diagonal PPML gravity MLE against 7,166 disjoint new entrants (β_NE = +0.904, F(2, 11) = 0.95, p = 0.416; Panel b top) and the synchronous 2025 Q4 Crum & Forster MGA exit across Washington and Oregon (Panel b bottom).](figures/fig3_carrier_flows_and_mga_isolation.png)

### 5.3 Structural Destination Flows (PPML Gravity) and Conduct

To test whether awakened switchers flow into active acquisition channels rather than reallocating by legacy firm size—while excluding self-origin diagonals ($i \ne j$)—Table 5 estimates a **one-step 132-cell off-diagonal PPML gravity model** (Santos Silva & Tenreyro, 2006), $\mathbb{E}[y_{ij}] = \exp(\alpha_i + \beta_{\text{NE}} \ln\text{NE}_j + \beta_{\text{Inc}} \ln\text{Inc}_j)\mathbf{1}[i \ne j]$, across 351 post-reform bilateral switches with exact leave-one-destination-out cluster jackknife ($CV_{3J}$) standard errors and finite-sample $F(2, G - 1)$ tests following MacKinnon, Nielsen, & Webb (2023).

<!-- AUTO_TABLE:T5 -->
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
<!-- END_AUTO_TABLE:T5 -->

*Table 5. Structural carrier destination-flow tests: one-step off-diagonal PPML gravity MLE across all twelve surviving carriers (Column 1), 90-cell double leave-one-out dropping CNA and Nationwide (Column 2), and pre-reform 2023–2024 Q2 entrants (Column 3), with exact CV_3J cluster-jackknife SEs (MacKinnon, Nielsen, & Webb, 2023), finite-sample F(2, G-1) tests of H_0: (β_NE, β_Inc) = (1, 0), and origin-side diagnostics. Source: Washington L&I registries (2021–2026).*

Across all twelve carriers (Column 1), destination flows track **7,166 disjoint post-reform new entrants** (`2024 Q3–2025 Q3`) with near-unit elasticity—**$\hat{\beta}_{\text{NE}} = +0.904$** ($CV_{3J}$ SE 0.087, $t_{11} = +10.43$, $p < 0.001$; LOO $[+0.85, +0.95]$)—and zero legacy-stock weight ($\hat{\beta}_{\text{Inc}} = -0.048$, $p = 0.379$), passing the joint test $H_0: (\beta_{\text{NE}}, \beta_{\text{Inc}}) = (1, 0)$ ($F(2, 11) = 0.95$, $p = 0.416$). Dropping CNA and Nationwide (Column 2) preserves the slope ($+0.974$, $F = 0.58$) yet loses precision under $CV_{3J}$ ($p = 0.183$) as collinearity climbs to $0.84$ (dropping Merchants shifts $\hat{\beta}_{\text{NE}}$ to $+0.31$), while origin-side outflow closure is null ($r = +0.285$, $p = 0.369$). Consistent with Section 3.1's observational-equivalence remark, switchers track active acquisition and distribution channels without identifying unobserved price spreads. On conduct (Table 4 Panel B), 540-day license suspensions flip sign across specifications (Donut vs. 2023 $-0.60$, $p = 0.366$; vs. 2022–2023 $-1.25$, $p = 0.028$; LL $+1.81$, $p = 0.143$) and legal bond impairments remain flat ($+0.05$, $p = 0.603$ on a 0.09 percent baseline depressed by `RCW 18.27.040(3)`), leaving conduct inconclusive.

### 5.4 Auxiliary Four-State Macro Consistency

To verify whether statutory bond hikes trigger large aggregate establishment contractions beyond Washington, Figure 4 and Online Appendix Table A2 Panels A–B examine all four major 2023–2025 contractor bond reforms—California ($15k $\to$ $25k, Jan 2023), Oregon ($20k $\to$ $25k, Jan 2024), Washington (Jul 2024), and New Jersey ($500 $\to$ $10k–$50k, Apr 2025)—against forty-five never-treated states (`2019 Q1–2026 Q2`). Avoiding staggered TWFE bias (Goodman-Bacon, 2021; de Chaisemartin & D'Haultfœuille, 2020; Sun & Abraham, 2021; Roth et al., 2023; Borusyak, Jaravel, & Spiess, 2024), I pair Synthetic Difference-in-Differences (Arkhangelsky et al., 2021; solved via simplex projection, Duchi et al., 2008) with Callaway and Sant'Anna (2021) dynamic DiD, Ferman and Pinto (2019) inference, spatial randomization inference (Conley & Taber, 2011; MacKinnon & Webb, 2020), HonestDiD polyhedral bounds (Rambachan & Roth, 2023), and 76 contiguous border-county pairs with two-way clustering (Dube et al., 2010; Cameron, Gelbach, & Miller, 2011; MacKinnon & Webb, 2018).

![Figure 4. Auxiliary four-state (CA, OR, WA, NJ) and 76 border-county consistency alongside Washington versus Oregon CCB entrant specialty shares. Panel a compares Callaway–Sant'Anna event-study and 76 border-pair estimates on the log establishment ratio within ±3 percent. Panel b shows per-state establishment SDIDs (top) and quarterly specialty-share shifts across Washington (+2.49 pp active) and the Oregon CCB placebo (+2.23 pp; DiD +0.26 pp, p = 0.745, bottom).](figures/fig4_macro_external_validity_and_w2_1099.png)

Normalizing specialty-trade counts by total private establishments (`NAICS 238 / 10`) removes the `2023 Q2` administrative purge in Washington and Oregon and yields flat aggregate firm counts: pooled SDID equals **$-0.0022$** (spatial RI $p = 0.852$; CS-DiD $-0.0021$, 80 percent MDE 3.93 percent), confirming statistical equivalence (Schuirmann, 1987), corroborated by residential-versus-commercial DDD ($+0.0033$, $p = 0.898$), 76 border pairs ($-0.0081$, $p = 0.818$), HonestDiD bounds at $\bar{M} = 0.5$ ($[-0.0329, +0.0396]$), and Washington's $5\times$–$10\times$ ridge SDID ($-0.0180$ to $-0.0172$, $N_{\text{eff}} = 7.4$–$19.3$; Figure A2a). Crucially, however, Online Appendix Table A2 Panel A documents **negative per-state W-2 payroll SDIDs in every reform state—California ($-0.0329$), Washington ($-0.0343$), Oregon ($-0.0513$), and New Jersey ($-0.0018$)** (pooled $-0.0301$, $p = 0.044$; CS-DiD $-0.0429$; border pairs $-0.0290$, $p = 0.313$). Census Nonemployer Statistics (Figure A1) expose Washington's $+0.0874$ pre-law 2021–2023 surge and California's post-reform null ($+0.0155$, $p = 0.778$), confirming regional mortgage-rate cycles confound state-level payroll outcomes and keeping macro panels strictly auxiliary to the Washington RD.

---

## 6. Sufficient-Statistics Welfare Calibration and Procedural Reform

Evaluating Equation (5) via 80-point lognormal quantile quadrature (Einav, Finkelstein, & Cullen, 2010; Chetty, 2009), I separate empirical loss inputs cleanly from calibrated cost parameters and bridge our switching findings directly into welfare accounting.

**Empirical vs. Calibrated Parameter Provenance.** Three audited registries anchor empirical claim distributions: Minnesota (`MN DLI`, 54.7 claims across 16,000 builders = **0.34 percent/yr**, truncated mean $27,500, uncensored $\mathbb{E}[L]$ of $32,764), Virginia (`VA DPOR`, 66 claims across 88,803 regulants including individual tradesmen = **0.07 percent/yr** lower bound, $\mathbb{E}[L]$ of $14,567), and Maryland (`MD MHIC`, remodeling $\mathbb{E}[L]$ of $10,273 benchmarked at 0.34 percent/yr). Preference and administrative costs are **exogenously calibrated**—$\lambda_{\text{cons}} = 1.75$ (sensitivity $[1.25, 2.00]$), $\kappa_{\text{adj}} = 0.25$, $\kappa_{\text{rf}} = 0.10$, $c_{\text{cap}} \in \{5, 10, 15, 25\}$ bps, and recurring servicing $f_{\text{serv}}$ of $12/yr (stress-tested to symmetric $5/yr and $0)—so conclusions isolate **break-even screening hurdles** and **first-order procedural wedges**.

![Figure 5. Sufficient-statistics welfare frontier on MN DLI's audited 0.34 percent claim frequency under continuous-bond accounting. Panel a maps extensive break-even screening hurdles across capital loads and household risk weights alongside the intensive $12k→$30k hurdle and VA DPOR's 0.07 percent benchmark. Panel b maps the symmetric litigation plane across public-RF and private-bond court costs (λ = 1.75, 10 bps, δ = 10%), spotlighting RCW 18.27.040(6) settlement versus pure fee-shifting (−$9.56/firm-yr at 100%).](figures/fig5_sufficient_statistics_frontier.png)

<!-- AUTO_TABLE:T6 -->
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
<!-- END_AUTO_TABLE:T6 -->

*Table 6. Sufficient-statistics welfare calibration on audited claim frequencies (MN 0.34%, VA 0.07%, MD 0.34% remodeling). Panel A reports Washington's intensive $12k → $30k break-even screening. Panel B maps the MN 0.34% symmetric litigation plane (10 bps, δ = 10%) and decomposes RCW 18.27.040(6) into pretrial settlement versus pure fee-shifting (exact $15.30/firm-yr wedge, Proposition 2). Panel C reports extensive hurdles, servicing sensitivity, L > $5,000 deconvolution, Kleiner & Soltas (2023) Type-I exclusion, and IO switching-friction dissipation reported in both 5-year amortized annual flow (dollars per firm-year at 20 percent turnover) and one-time stock terms ($50–$100/switch).*

Four welfare conclusions emerge from Figure 5 and Table 6:

1. **Washington's Intensive $12k-to-$30k Break-Even Hurdle (Table 6 Panel A):** On Minnesota's 0.34 percent baseline, raising limits from $12,000 to $30,000 at zero incremental screening ($\Delta\delta = 0$) lowers welfare at every capital load $\ge 10$ bps ($\Delta W$ of −$2.98 to −$29.98/firm-year at $\delta_{\text{ext}} = 0\%$, vs. +$6.02 at 5 bps), requiring incremental default screening $\Delta\delta^{\ast}$ of **2.2, 8.9, and 22.3 percent** (**3.3, 10.0, and 23.5 percent** at $\delta_{\text{ext}} = 10\%$) to break even. (Even if Washington's single-state $+2.25$ pp specialty shift—refuted by Section 4.4's null Oregon placebo—were included as an upper-bound scope cost of $0.83–$4.95/firm-yr, 10-bps $\Delta\delta^{\ast}$ would move only to 2.8–5.9 percent.)
2. **Centerpiece Finding: Procedural Court Barriers and the Fee-Shifting Asymmetry Theorem (Table 6 Panel B & Figure 5b):** Claim-adjudication procedure dominates the private-versus-public choice by an order of magnitude. At 10 bps ($\lambda = 1.75$, $\delta = 10\%$) on MN 0.34 percent, administrative Pure RF yields **+$9.23** and administrative Private Surety yields **+$5.74**/firm-year, whereas Washington's Superior Court prerequisite (`RCW 18.27.040(3)`, $C_{\text{litig}}$ near $5,000) collapses Private Surety to **−$19.15/firm-year**—strictly worse than No Mandate ($0). Whenever both institutions require civil litigation ($\ge$ $2,500), No Mandate dominates. Applying Proposition 2 and Equation (6) to `RCW 18.27.040(6)` exposes why statutory fee-shifting cannot substitute for administrative adjudication: pretrial settlement ($\phi_{\text{settle}}$) eliminates court waste and recovers +$5.74 at 100 percent (breaking even at $\phi_{\text{settle}} \ge 79\%$), whereas **pure prevailing-party fee-shifting ($\phi_{\text{shift}}$) remains strictly negative at −$9.56/firm-year even at 100 percent recovery**, trailing settlement by the exact closed-form wedge $\theta C_{\text{litig}}$ of $15.30/firm-year (0.00306 × $5,000) while pulling socially wasteful small claims into Superior Court. Replacing judicial barriers with administrative adjudication therefore delivers **+$25 to +$30/firm-year** (+$24.89 on private surety; +$28.38 moving to an administrative fund; +$30.27 removing civil-judgment hurdles on public funds).
3. **Extensive Hurdles, Servicing, Deconvolution, and Type-I Exclusion (Table 6 Panel C & Figure 5a):** Under benchmark overhead ($3/yr annualized issuance plus $12/yr servicing), Private Surety at $\delta = 0\%$ requires extensive screening $\delta^{\ast}$ of **4.8, 12.4, 15.7, and 22.3 percent** across 5–25 bps (spanning 11.0–35.9 percent over $\lambda \in [1.25, 2.00]$ at 10–25 bps), whereas Virginia's 0.07 percent frequency leaves No Mandate optimal ($\delta^{\ast} > 99\%$). Three audits discipline these hurdles: (i) imposing symmetric public-private servicing ($f_{\text{serv}} = f_{\text{rf}}$ of $5/yr) cuts 10-bps $\delta^{\ast}$ to **7.6 percent** and lets 5-bps Private Surety (+$9.85) beat Pure RF at $\delta = 0\%$; (ii) jointly deconvolving judgment-gated MN and VA claims for $L > 5,000$ left truncation plus right censoring preserves every ranking (MN $\theta_{\text{lat}} = 0.380\%$, $28,867, 10-bps $\delta^{\ast} = 12.8\%$; VA 0.200 percent, $5,613, No Mandate optimal); and (iii) **Kleiner & Soltas (2023) Type-I false exclusion** of 0.25–2.00 percent of solvent contractors ($5–$40/firm-yr at $2,000/yr surplus) raises 10-bps $\delta^{\ast}$ from 12.4 to **15.7–38.8 percent**.
4. **Bridging Market Churn into Welfare Accounting (Table 6 Panel C):** Connecting Sections 4–5 directly to Equation (5), while carrier switching redistributes markup rents with zero net utilitarian weight, real contractor search, quote comparison, and underwriting transition costs are *not* transfers. Valuing real switching friction conservatively at **$50 to $100 per switch** (Honka, 2014), the policy-induced switching surge of `+5.57` (tight) to `+9.71` (full cycle) percentage points dissipates **$2.79–$5.57 (tight) to $4.86–$9.71 (full cycle) per active firm** in one-time transition stock—equivalent, on Table 6's annualized flow basis at our $\tau_{\text{turn}} = 0.20$ five-year turnover horizon, to **$0.56–$1.11/firm-year (tight) and $0.97–$1.94/firm-year (full cycle)** (adding 2 to 11 percent to the annual 10-to-15-bps capital load on the $18,000 hike). Simultaneously, by Equation (2), skimming low-inertia ($\kappa_L$) shoppers off legacy books leaves a less elastic stayer pool ($\pi_t \downarrow$), risking higher equilibrium renewal markups once carriers re-optimize filed manuals (Farrell & Klemperer, 2007; Ericson, 2014). Two auxiliary administrative tools complement procedural reform: electronic API bond filing saves roughly $7.00/firm-year gross at 20 percent turnover before state IT costs, and renewal-notice risk-tier benchmarks conditionally lower search friction without adverse-selection unraveling strictly because commercial surety is individually risk-rated (Handel, 2013).

---

## 7. Conclusion and Research Roadmap

Mandatory commercial surety bonds sit at the intersection of delegated risk regulation, imperfectly competitive insurance markets, and statutory civil procedure. Exploiting Washington's July 2024 2SHB 1534 bond hike across 161,602 contractors and 177,416 active bonds yields three unified lessons. First, multiplying statutory limits 2.5 times produces **no large aggregate incumbent contraction**—confirmed across all 24,683 scheduled renewals (linear Full-Cycle Wald $-0.47$ pp; quadratic $+5.64$ pp), the predetermined zero-drift two-year cohort (ITT $+0.32$ and $+0.40$ pp), rebounding total entry, flat auxiliary four-state establishments ($-0.0022$), and an Oregon CCB placebo confirming Washington's specialty-share shift tracks the regional housing cycle (DiD $+0.26$ pp, $p = 0.745$). Second, on the exact same cutoff, **organic cross-carrier switching surges sharply** ($+5.21$ pp Pure 2024; $+5.57$ pp RD-DiD; $+9.71$ pp full cycle; $+4.83$ pp dropping Liberty Mutual), persisting above the $10,000 credit threshold ($+7.44$ pp), across all eight balanced surviving insurer groups (mean $+10.22$ pp, including captive State Farm) alongside 95.42 percent same-number riders, and flowing unit-elastically into active new-entrant channels ($\hat{\beta}_{\text{NE}} = +0.904$, $F(2, 11) = 0.95$, $p = 0.416$). Third, calibrated welfare analysis and the **Fee-Shifting Asymmetry Theorem** prove that Washington's Superior Court bond barrier (`RCW 18.27.040(3)`) remains welfare-destroying even at 100 percent fee-shifting (−$9.56/firm-year, trailing settlement by exactly $15.30/firm-year), while policy-induced switching adds $0.56–$1.94/firm-year amortized ($2.79–$9.71/firm one-time) in real transition friction; replacing judicial hurdles with administrative claim adjudication (+$25 to +$30/firm-year) strictly dominates raising statutory face values.

Because public registries omit policy premiums and point-in-time historical snapshots, two targeted Washington `RCW 42.56` public-records requests define the direct Phase-2 agenda: (i) retrieving Washington Office of the Insurance Commissioner SERFF rate-and-rule filings for all twelve surviving carriers to separate filed-rate back-book harvesting from heterogeneous risk-pricing slopes and estimate structural switching costs directly; and (ii) obtaining uncensored point-in-time L&I bond snapshots and Superior Court payout records to eliminate active-registry censoring and identify consumer recovery elasticities directly.

---

## Appendix A: Proofs of Propositions 1 and 2

### A.1 Proof of Proposition 1 (Dynamic Selection, Strict Supermodularity, Global Submodularity, and Bellman Pricing)

Let each contractor carry persistent switching-cost type $\kappa_i \in \{\kappa_L, \kappa_H\}$ with $\kappa_L < \kappa_H$, initial low-cost share $\pi_1 \in (0, 1)$, and i.i.d. per-period quote/attention shock $\varepsilon_{it} \sim F_{\varepsilon}$ with smooth, **strictly log-concave density $f_{\varepsilon} > 0$ on $\mathbb{R}$**. By Bagnoli and Bergstrom (2005), strict log-concavity of $f_{\varepsilon}$ guarantees strict log-concavity of $F_{\varepsilon}$ (strictly decreasing reverse hazard $r_{\varepsilon}(u) = f_{\varepsilon}(u) / F_{\varepsilon}(u)$). For perceived dollar markup spread $x = \phi_{\text{sal}} B \Delta m_j > 0$, type $k \in \{L, H\}$ stays with probability $F_{\varepsilon}(\kappa_k - x)$ and switches with probability $q_k(x) = 1 - F_{\varepsilon}(\kappa_k - x)$, where $q_H(x) < q_L(x)$ strictly inside $(0, 1)$.

1. *Exit margin:* Firm $i$ exits if and only if $\min_k p_k(B_1, s_i, 1) > \Pi_i$. Whenever $(\gamma - 1)(c_{\text{cap}} + m_1)B_0 + [c_{\text{loss}}(s_i, B_1) - c_{\text{loss}}(s_i, B_0)] \ll \Pi_i$ on the prime support, exit is near zero and confined to the credit-impaired tail.
2. *Bayes dynamic selection and strictly decreasing mixture hazard:* Starting from $\pi_t \in (0, 1)$ at spread $x_t > 0$, Bayes' Rule (Equation (2)) yields $\pi_{t+1} < \pi_t$ because $F_{\varepsilon}(\kappa_L - x_t) < F_{\varepsilon}(\kappa_H - x_t)$. Define cohort retention $R_t(x) = \pi_t F_{\varepsilon}(\kappa_L - x) + (1 - \pi_t) F_{\varepsilon}(\kappa_H - x)$ and switching hazard $h_t(x) \equiv -R_t'(x) / R_t(x) = w_t(x) h_L(x) + (1 - w_t(x)) h_H(x)$, where $w_t(x) = \pi_t F_{\varepsilon}(\kappa_L - x) / R_t(x) \in (0, 1)$ and $h_k(x) = r_{\varepsilon}(\kappa_k - x)$. Because $F_{\varepsilon}$ is strictly log-concave and $\kappa_L - x < \kappa_H - x$, reverse-hazard monotonicity gives $h_L(x) > h_H(x)$ everywhere. Differentiating $h_t(x)$ with respect to $\pi_t$ at fixed $x$ yields:
   $$\frac{\partial h_t(x)}{\partial \pi_t} = \frac{w_t(x)\big(1 - w_t(x)\big)}{\pi_t(1 - \pi_t)} \big(h_L(x) - h_H(x)\big) > 0$$
   Hence $\pi_{t+1} < \pi_t \implies h_{t+1}(x) < h_t(x)$ strictly at every $x$.
3. *Monotonic harvesting markups without concavity (Edlin & Shannon, 1998) and Bellman entry pricing:* Even though a two-type mixture need not be log-concave, $\ln \Pi_t(m_j) = \ln(m_j B) + \ln R_t(\phi_{\text{sal}} B(m_j - m_1))$ satisfies strict supermodularity globally:
   $$\frac{\partial^2 \ln \Pi_t(m_j)}{\partial m_j \, \partial (-\pi_t)} = +\phi_{\text{sal}} B \frac{\partial h_t\!\big(\phi_{\text{sal}} B(m_j - m_1)\big)}{\partial \pi_t} > 0$$
   By Edlin and Shannon (1998), every optimal harvesting markup $m_j^{\ast}(t; B)$ rises with tenure without requiring profit concavity. Cohort churn $S_t = 1 - R_t(x_t^{\ast})$ declines ($S_{t+1} < S_t$) if and only if selection dominance holds: $(\pi_t - \pi_{t+1})[q_L(x_t^{\ast}) - q_H(x_t^{\ast})] > R_{t+1}(x_t^{\ast}) - R_{t+1}(x_{t+1}^{\ast})$. In a two-phase invest-then-harvest Bellman game (Farrell & Klemperer, 2007; Ericson, 2014) with continuation value $V_2^{\ast} > 0$, period-1 profit $\Pi_1(m_1^{\text{in}}) = [m_1^{\text{in}} B + \beta V_2^{\ast}] D_1(m_1^{\text{in}}, B)$ has $\partial^2 \ln \Pi_1 / (\partial m_1^{\text{in}} \partial (\beta V_2^{\ast})) = -B / (m_1^{\text{in}} B + \beta V_2^{\ast})^2 < 0$, driving optimal entry markups strictly downward subject to statutory rate-adequacy floors ($m_1^{\text{in}} \ge 0$; Washington `RCW 48.19.020`, *"rates shall not be excessive, inadequate, or unfairly discriminatory"*).
4. *Global submodularity under free repricing ($m_1 \ge 0$) vs. filed percentage-rate rigidity:* Rewriting harvesting profit in dollar-spread coordinates $x = \phi_{\text{sal}} B(m_j - m_1)$ yields $\Pi_t(x; B) = (m_1 B + x / \phi_{\text{sal}}) R_t(x)$, whose log cross-partial is Equation (3): $\le 0 \iff m_1 \ge 0$. Under `RCW 48.19.020` ($m_1 \ge 0$), Edlin and Shannon (1998) imply free repricing leaves $x^{\ast}$ invariant ($m_1 = 0$) or strictly decreasing ($m_1 > 0$), so $\Delta S_t \le 0$. Conversely, under short-run filed percentage-rate rigidity ($\Delta m_j(t; B_1) \ge \Delta m_j^{\ast}(t; B_0)$), multiplying $B_0 \to \gamma B_0$ raises perceived spreads $x_1(t) = \gamma B_0 \Delta m_j(t; B_1) > x_0(t)$ and switching $\Delta S_t > 0$ across tenures and above $B_{\text{cliff}}$, while silent blanket riders ($\phi_{\text{sal}}^{\text{blanket}} < 1$) strictly lower $S_t(\phi_{\text{sal}}^{\text{blanket}} x_1) < S_t(x_1)$. $\square$

### A.2 Proof of Proposition 2 and Exact Calibration Parameters

Equation (5) evaluates net social welfare per firm-year via 80-point quantile quadrature on $L \sim \text{LogNormal}(\mu, \sigma = 1)$ fitted to audited claim schedules: Minnesota (`MN DLI`: truncated mean $27,500 at $75,000 cap, uncensored $\mathbb{E}[L]$ of $32,764, $\theta_0 = 0.34\%$/yr from 54.7 claims across 16,000 builders), Virginia (`VA DPOR`: $10,365 at $20,000 cap, uncensored $\mathbb{E}[L]$ of $14,567, $\theta_0 = 0.07\%$/yr across 88,803 regulants including individual tradesmen), and Maryland (`MD MHIC`: $8,250 at $20,000 cap, uncensored $\mathbb{E}[L]$ of $10,273, benchmarked at 0.34%/yr). Jointly deconvolving $L > 5,000$ left truncation plus right censoring via $\mathbb{E}[\min(L, B_{\text{cap}}) \mid L > 5,000] = \bar{P}_{\text{obs}}$ and $\theta_{\text{lat}} = \theta_{\text{obs}} / \Pr(L > 5,000)$ gives Minnesota $\mu_{\text{lat}} = 9.7705$, $\Pr(L > 5,000) = 89.5\%$, $\theta_{\text{lat}} = 0.380\%$, $\mathbb{E}[L_{\text{lat}}]$ of $28,867 (expected loss $109.67 vs. $111.40; 10-bps $\delta^{\ast} = 12.8\%$) and Virginia $\mu_{\text{lat}} = 8.1328$, $\Pr(L > 5,000) = 35.0\%$, $\theta_{\text{lat}} = 0.200\%$, $\mathbb{E}[L_{\text{lat}}]$ of $5,613 (No Mandate optimal). Calibrated parameters are $\lambda_{\text{cons}} = 1.75$ (sensitivity $[1.25, 2.00]$; Chetty's 2009 CRRA formula yields $[1.38, 2.37]$), $\kappa_{\text{adj}} = 0.25$, $\kappa_{\text{rf}} = 0.10$, $\psi = 0.25$, $\eta_{\text{mh}} = 0.15$, $B_{\text{cliff}}$ of $10,000, $f_{\text{rf}}$ of $5, $c_{\text{rf,cap}} = 5$ bps, continuous-bond private overhead $\tau_{\text{turn}}(f_{\text{file}} + c_{\text{pull}} S(B)) + f_{\text{serv}} + C_{\text{excl}} S(B)$ ($\tau_{\text{turn}} = 0.20$, $f_{\text{file}}$ of $10 API vs. $45 paper, $c_{\text{pull}}$ of $5, $f_{\text{serv}}$ of $12/yr stress-tested to $8, symmetric $5, and $0/yr), and Type-I exclusion $C_{\text{excl}} \in \{0, 5, 10, 20, 40\}$/firm-yr (Kleiner & Soltas, 2023).

1. *Proof of Fee-Shifting Asymmetry (Equation (6)) and Small-Claim Over-Litigation:* In Equation (4), pretrial settlement ($\phi_{\text{settle}} = \phi$) sets $C_{\text{eff}} = C_{\text{soc}} = (1 - \phi) C_{\text{litig}}$ (so $C_{\text{soc}} - C_{\text{eff}} = 0$), whereas pure fee-shifting ($\phi_{\text{shift}} = \phi$) sets $C_{\text{eff}} = (1 - \phi) C_{\text{litig}}$ and $C_{\text{soc}} = C_{\text{litig}}$ (so $C_{\text{soc}} - C_{\text{eff}} = \phi C_{\text{litig}}$). Because the indicator $\mathbf{1}[\text{Pay}_{0,B}(L) > (1 - \phi) C_{\text{litig}}]$, transfer term $(\lambda_{\text{cons}} - 1 - \kappa_{\text{adj}})\text{Pay}_{0,B}(L)$, consumer barrier $-\lambda_{\text{cons}}(1 - \phi) C_{\text{litig}}$, screening term $W_{\text{screen}}$, and overhead $C_{\text{uw}}$ are identical across both regimes, subtracting Equation (5) yields Equation (6) identically: $W_{\text{settle}}(\phi) - W_{\text{shift}}(\phi) \equiv \theta \phi C_{\text{litig}} \Pr(\text{Pay}_{0,B}(L) > (1 - \phi) C_{\text{litig}}) > 0$. At $\phi = 1$, $W_{\text{settle}}(1) = W_{\text{admin}}$ and $\Pr(\text{Pay}_{0,B}(L) > 0) = 1$, giving $W_{\text{shift}}(1) = W_{\text{admin}} - \theta C_{\text{litig}} < 0 \iff \theta C_{\text{litig}} > W_{\text{admin}}$ (on MN 0.34% at $\delta = 10\%$, $\theta = 0.00306$, so $\theta C_{\text{litig}}$ equals $15.30 > $5.74 and $W_{\text{shift}}(1)$ equals −$9.56, matching Table 6 Panel B to the cent). Moreover, evaluating Equation (4)'s integrand at the marginal filing threshold $\text{Pay}_{0,B}(L) = C_{\text{eff}} = (1 - \phi) C_{\text{litig}}$ cancels $\lambda_{\text{cons}} C_{\text{eff}}$ exactly and leaves net social surplus $(\lambda_{\text{cons}} - 1 - \kappa_{\text{adj}}) C_{\text{eff}} - \lambda_{\text{cons}} C_{\text{eff}} - (C_{\text{litig}} - C_{\text{eff}}) = -\kappa_{\text{adj}}(1 - \phi) C_{\text{litig}} - C_{\text{litig}} < 0$, proving every marginal claim pulled into Superior Court by fee-shifting destroys social welfare. (At $C_{\text{litig}}^{\text{bond}}$ equal to $10,000, Private Surety shifts mechanically from −$19.15 to −$8.29 solely via claim suppression of wasteful mid-sized suits.)
2. *IO Switching Friction Bridge, API Overhead, and Active-Choice:* Valuing real search and re-underwriting costs at $c_{\text{sw}}$ between $50 and $100 per induced switch across the `+5.57` pp tight and `+9.71` pp full-cycle LATEs gives one-time transition dissipation of $2.79–$5.57 (tight) to $4.86–$9.71 (full cycle) per active firm, or $0.56–$1.11/firm-year and $0.97–$1.94/firm-year amortized across our five-year continuous-bond turnover horizon ($\tau_{\text{turn}} = 0.20$; Table 6 Panel C). Gross paper-versus-API savings equal $\tau_{\text{turn}}(45 - 10)$, or $7.00/firm-year before agency IT costs, and Active-Choice renewal notices raise welfare conditionally strictly because surety is individually risk-rated (Handel, 2013). $\square$

---

## Appendix B: Carrier-Level Audits, Out-of-Sample Blanket Shares, and Unbroken-Cycle Diagnostics

Online Appendix Table A1 documents all twelve surviving Washington NAIC parent groups, pairing corporate type with `bondaccountid` rider retention among stayers, strictly out-of-sample (`z ∈ [+121, +183]`) versus in-sample (`z ∈ [+45, +120]`) July 1 blanket shares, general versus specialty upgrade switching rates, and uniform $\pm 120$-day local-linear discontinuities (Panel A). Panel B reports top bilateral corridors (`358 → 599`, Top-5 share `73.0%`), predetermined uncensored switcher covariates, and run-off audits for **Great American (`0084`, 62.0 percent in 2024 vs. 12.1 percent in 2023)** and **AmTrust/Wesco (`2538`, 66.8 percent in 2021)** alongside Hartford and Crum & Forster. Panel C reports unbroken-cycle continuous incumbents (`pre_bond_aligned_15d = 1`) versus offset incumbents (`= 0`), confirming the tight-window `1.63×–2.21×` baseline ratio collapses to `1.03×–1.12×` across the full cycle (`3.11%` vs. `3.02%` among 10+ year veterans) with non-monotonic full-cycle LATEs. Panel D reports all strictly out-of-sample July 1 blanket statutory rider DDD specifications with exact carrier-permutation RI.

<!-- AUTO_TABLE:TA1 -->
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
<!-- END_AUTO_TABLE:TA1 -->

*Table A1. All twelve surviving Washington NAIC surety groups: administrative bondaccountid rider retention (conditional on staying), strictly out-of-sample (z ∈ [+121, +183]) versus in-sample stayer July 1 blanket shares, general versus specialty upgrade switching rates, uniform local-linear switching discontinuities (Panel A), top bilateral corridors, predetermined uncensored switcher covariates and Great American / AmTrust run-off audits (Panel B), the tight-versus-wide unbroken-cycle audit (pre_bond_aligned_15d = 1 vs. 0; Panel C), and strictly out-of-sample July 1 blanket statutory rider regressions (Panel D).*

---

## Appendix C: Auxiliary Macro Tables, Micro RD Sensitivity Matrix, and Replication Crosswalk

Online Appendix Figure A1 and Table A2 collect the auxiliary four-state QCEW and 76 border-county main estimates (Panel A), full macro robustness matrix—polyhedral Rambachan and Roth (2023) bounds, low-regularization SDID and unpenalized SCM (Abadie, Diamond, & Hainmueller, 2010), 2025 Q4 vintage truncation, leave-one-state-out exclusions, BLS BED construction flows, and 2019–2024 Census NES pre-trend falsification (Figure A1a–b; Panel B)—and the 50-state residential contractor regime summary alongside the administrative API and variable crosswalk (`m8qx-ubtq`, `bzff-4fmt`, Oregon CCB `g77e-6bhs`, `bondaccountid`, `pre_bond_aligned_15d`, `in_org_tight`, `bshare_stay`; Panel C).

![Figure A1. Annual 2019–2024 Census Nonemployer Statistics (NES) pre-trend falsification of W-2 to 1099 substitution. Panel a plots log(NES_238 / QCEW Emp_238) relative to 45 control states (2019 = 0), exposing Washington's +0.0874 pre-law surge (2021–2023) and California's null (p = 0.778). Panel b compares annual 1099 additions against W-2 payroll changes.](figures/figA1_nes_1099_pretrend_falsification.png)

<!-- AUTO_TABLE:TA2 -->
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
<!-- END_AUTO_TABLE:TA2 -->

*Table A2. Auxiliary four-state QCEW and 76 border-county consistency estimates including all four negative per-state W-2 payroll SDIDs (Panel A), macro robustness matrix, BLS BED flows, and 2019–2024 Census NES pre-trend falsification (Panel B), and the 50-state residential contractor regime summary alongside the WA L&I and Oregon CCB API replication crosswalk (Panel C).*

Online Appendix Figure A2 and Table A3 report Washington's SDID ridge-regularization trajectory ($1\times$ to $10\times$, $N_{\text{eff}} = 1.0 \to 19.3$, $\hat{\tau}_{\text{WA}} \in [-0.023, -0.017]$; Figure A2a), the complete Lee (2009) selection breakdown frontier with 1,000-draw day-clustered bootstraps (RD-DiD $\Delta P_{\text{in}} = -0.74$ pp, 90.7 percent $> 0$, one-sided $p = 0.093$, zero-crossing $+1.37$ pp / $+1.44$ SE, 95 percent CI upper edge $+2.12$ pp $\to -3.24$ pp; Pure 2024 $\Delta P_{\text{in}} = +0.04$ pp, $p = 0.979$, 78.8 percent $> 0$, $p = 0.212$; Figure A2b), and the complete micro RD sensitivity matrix: all eight linear ($p = 1$) bandwidth-by-kernel combinations ($\pm 120$ to $\pm 45$ days $\times$ Uniform/Triangular; non-donut switching LATEs $+4.31$ to $+7.45$ pp alongside true zero-overlap `Donut ±15d` LATEs significant across all six `{120, 90, 60}` cells at $p = 0.002$–$0.039$, seven of eight across $\pm 45$d, lifting `±60d` Triangular to $+9.46$ pp, $p = 0.019$; Panel A), matched quadratic ($p = 2 / p = 2$) Tight-FS Exit cross-checks, two-year Pure 2024 quadratic exit (`+2.50` ITT, `+4.81` Wald, $p = 0.369$), Year-FE Fuzzy CCT and Anderson–Rubin honest bounds, subgroups, and the electrical placebo (Panel B), plus 2021–2023 baseline curvature, two-year yearly baseline linear jumps (`2021: +3.18`, `2022: +0.08`, `2023: +5.33`), `rddensity`, and odd-year drift audits (Panel C).

![Figure A2. Washington SDID ridge-regularization trajectory (Panel a; 1× to 10× ridge expands effective donors from 1.0 to 19.3 while holding τ_WA in [−0.018, −0.017]) and Lee (2009) selection breakdown frontier (Panel b; observed ΔP_in = −0.74 pp, zero-break +1.37 pp, fixed-q Imbens–Manski 95 percent CI [+2.24, +11.73] pp, RD-DiD bootstrap 90.7% > 0, Pure 2024 78.8% > 0).](figures/figA2_wa_sdid_ridge_and_lee_breakdown.png)

<!-- AUTO_TABLE:TA3 -->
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
<!-- END_AUTO_TABLE:TA3 -->

*Table A3. Complete Washington micro RD sensitivity matrix: linear (p = 1) bandwidth-by-kernel combinations across ±120 to ±45 days including true zero-overlap Donut ±15d switching LATEs (well-powered across ±120d to ±60d with F = 90–692 and 6/6 significant at p < 0.04, whereas ±45d extrapolates across a 30-day gap from only 30 days of support per side with F = 23.3 under triangular weights, mechanically widening estimates and SEs; Panel A), matched quadratic (p = 2 / p = 2) Tight-FS Exit cross-checks, two-year Pure 2024 quadratic exit, Year-FE Fuzzy CCT / AR honest bounds, subgroups, and electrical placebo (Panel B), and 2021–2023 seasonal curvature, two-year yearly linear jumps, density placebo, and odd-year drift audits (Panel C).*

---

## References

Abadie, A., Athey, S., Imbens, G. W., & Wooldridge, J. M. (2023). When should you adjust standard errors for clustering? *Quarterly Journal of Economics*, 138(1), 1–35.

Abadie, A., Diamond, A., & Hainmueller, J. (2010). Synthetic control methods for comparative case studies: Estimating the effect of California's tobacco control program. *Journal of the American Statistical Association*, 105(490), 493–505.

Akerlof, G. A. (1970). The market for "lemons": Quality uncertainty and the market mechanism. *Quarterly Journal of Economics*, 84(3), 488–500.

Arkhangelsky, D., Athey, S., Hirshberg, D. A., Imbens, G. W., & Wager, S. (2021). Synthetic difference-in-differences. *American Economic Review*, 111(12), 4088–4118.

Armstrong, T. B., & Kolesár, M. (2018). Optimal inference in a class of regression models. *Econometrica*, 86(2), 655–683.

Bagnoli, M., & Bergstrom, T. (2005). Log-concave probability and its applications. *Economic Theory*, 26(2), 445–469.

Barreca, A. I., Guldi, M., Lindo, J. M., & Waddell, G. R. (2011). Saving babies? Revisiting the effect of very low birth weight classification. *Quarterly Journal of Economics*, 126(4), 2117–2123.

Bebchuk, L. A. (1984). Litigation and settlement under imperfect information. *RAND Journal of Economics*, 15(3), 404–415.

Ben-Shahar, O., & Logue, K. D. (2012). Outsourcing regulation: How insurance reduces moral hazard. *Michigan Law Review*, 111(2), 197–248.

Blair, P. Q., & Chung, B. W. (2019). How much of a barrier to entry is occupational licensing? *British Journal of Industrial Relations*, 57(4), 919–943.

Boomhower, J. (2019). Drilling like there's no tomorrow: Bankruptcy, insurance, and environmental risk. *American Economic Review*, 109(2), 391–426.

Borusyak, K., Jaravel, X., & Spiess, J. (2024). Revisiting event-study designs: Robust and efficient estimation. *Review of Economic Studies*, 91(6), 3253–3285.

Boyd, J. (2002). Financial responsibility for environmental obligations: Are bonding and assurance rules fulfilling their promise? *Research in Law and Economics*, 20, 417–486.

Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. *Journal of Econometrics*, 225(2), 200–230.

Calonico, S., Cattaneo, M. D., & Titiunik, R. (2014). Robust nonparametric confidence intervals for regression-discontinuity designs. *Econometrica*, 82(6), 2295–2326.

Cameron, A. C., Gelbach, J. B., & Miller, D. L. (2011). Robust inference with multiway clustering. *Journal of Business & Economic Statistics*, 29(2), 238–249.

Cattaneo, M. D., Jansson, M., & Ma, X. (2020). Simple local polynomial density estimators. *Journal of the American Statistical Association*, 115(531), 1449–1455.

Chetty, R. (2009). Sufficient statistics for welfare analysis: A bridge between structural and reduced-form methods. *Annual Review of Economics*, 1(1), 451–488.

Cohen, A., & Siegelman, P. (2010). Testing for adverse selection in insurance markets. *Journal of Risk and Insurance*, 77(1), 39–84.

Conley, T. G., & Taber, C. R. (2011). Inference with "difference in differences" with a small number of policy changes. *Review of Economics and Statistics*, 93(1), 113–125.

Contractors State License Board. (2020). *Contractor's License Bond Study Pursuant to Senate Bill 610*. Sacramento, CA: California Department of Consumer Affairs.

Contractors State License Board. (2025). *Enforcement Statistics and Consumer Recovery Annual Summary*. Sacramento, CA: California Department of Consumer Affairs.

Davis, L. W. (2015). Bonding requirements for U.S. natural gas producers. *Review of Environmental Economics and Policy*, 9(1), 128–144.

de Chaisemartin, C., & D'Haultfœuille, X. (2020). Two-way fixed effects estimators with heterogeneous treatment effects. *American Economic Review*, 110(9), 2964–2996.

Dube, A., Lester, T. W., & Reich, M. (2010). Minimum wage effects across state borders: Estimates using contiguous counties. *Review of Economics and Statistics*, 92(4), 945–964.

Duchi, J., Shalev-Shwartz, S., Singer, Y., & Chandra, T. (2008). Efficient projections onto the $\ell_1$-ball for learning in high dimensions. *Proceedings of the 25th International Conference on Machine Learning*, 272–279.

Edlin, A. S., & Shannon, C. (1998). Strict monotonicity in comparative statics. *Journal of Economic Theory*, 81(1), 201–219.

Einav, L., & Finkelstein, A. (2011). Selection in insurance markets: Theory and empirics in pictures. *Journal of Economic Perspectives*, 25(1), 115–138.

Einav, L., Finkelstein, A., & Cullen, M. R. (2010). Estimating welfare in insurance markets using variation in prices. *Quarterly Journal of Economics*, 125(3), 877–921.

Ericson, K. M. M. (2014). Consumer inertia and firm pricing in the Medicare Part D prescription drug insurance exchange. *American Economic Journal: Economic Policy*, 6(1), 38–64.

Farrell, J., & Klemperer, P. (2007). Coordination and lock-in: Competition with switching costs and network effects. In M. Armstrong & R. Porter (Eds.), *Handbook of Industrial Organization* (Vol. 3, pp. 1967–2072). Amsterdam: Elsevier.

Farronato, C., Fradkin, A., Larsen, B., & Brynjolfsson, E. (2024). Consumer protection in an online world: An analysis of occupational licensing. *American Economic Journal: Applied Economics*, 16(3), 549–579.

Ferman, B., & Pinto, C. (2019). Inference in differences-in-differences with few treated groups and heteroskedasticity. *Review of Economics and Statistics*, 101(3), 452–467.

Finkelstein, A., & Poterba, J. (2004). Adverse selection in insurance markets: Policyholder evidence from the U.K. annuity market. *Journal of Political Economy*, 112(1), 183–208.

Goodman-Bacon, A. (2021). Difference-in-differences with variation in treatment timing. *Journal of Econometrics*, 225(2), 254–277.

Handel, B. R. (2013). Adverse selection and inertia in health insurance markets: When nudging hurts. *American Economic Review*, 103(7), 2643–2682.

Hendren, N. (2013). Private information and insurance rejections. *Econometrica*, 81(5), 1713–1762.

Honka, E. (2014). Quantifying search and switching costs in the U.S. auto insurance industry. *RAND Journal of Economics*, 45(4), 847–884.

Imbens, G. W., & Lemieux, T. (2008). Regression discontinuity designs: A guide to practice. *Journal of Econometrics*, 142(2), 615–635.

Imbens, G. W., & Manski, C. F. (2004). Confidence intervals for partially identified parameters. *Econometrica*, 72(6), 1845–1857.

Kleiner, M. M. (2000). Occupational licensing. *Journal of Economic Perspectives*, 14(4), 189–202.

Kleiner, M. M. (2006). *Licensing Occupations: Ensuring Quality or Restricting Competition?* Kalamazoo, MI: W.E. Upjohn Institute for Employment Research.

Kleiner, M. M., & Soltas, E. J. (2023). A welfare analysis of occupational licensing in U.S. states. *Review of Economic Studies*, 90(5), 2481–2516.

Kolesár, M., & Rothe, C. (2018). Inference in regression discontinuity designs with a discrete running variable. *American Economic Review*, 108(8), 2277–2304.

Lee, D. S. (2009). Training, wages, and sample selection: Estimating sharp bounds on treatment effects. *Review of Economic Studies*, 76(3), 1071–1102.

Lee, D. S., & Card, D. (2008). Regression discontinuity inference with specification error. *Journal of Econometrics*, 142(2), 655–674.

Lee, D. S., & Lemieux, T. (2010). Regression discontinuity designs in economics. *Journal of Economic Literature*, 48(2), 281–355.

MacKinnon, J. G., Nielsen, M. Ø., & Webb, M. D. (2023). Cluster-robust inference: A guide to empirical practice. *Journal of Econometrics*, 232(2), 272–299.

MacKinnon, J. G., & Webb, M. D. (2018). The wild bootstrap for few (treated) clusters. *Econometrics Journal*, 21(2), 114–135.

MacKinnon, J. G., & Webb, M. D. (2020). Randomization inference for difference-in-differences with few treated clusters. *Journal of Econometrics*, 218(2), 435–450.

Maryland Home Improvement Commission. (2024). *Guaranty Fund Annual Report*. Baltimore, MD: Maryland Department of Labor.

McCrary, J. (2008). Manipulation of the running variable in the regression discontinuity design: A density test. *Journal of Econometrics*, 142(2), 698–714.

Minnesota Department of Labor and Industry. (2025). *Contractor Recovery Fund Annual Claim Activity Report*. St. Paul, MN: State of Minnesota.

Muehlenbachs, L. (2015). A dynamic model of cleanup: Estimating sunk costs in oil and gas production. *International Economic Review*, 56(1), 155–185.

Oregon Construction Contractors Board. (2025). *Annual Performance Progress Report (APPR), Fiscal Year 2025*. Salem, OR: State of Oregon.

Oregon Construction Contractors Board. (2026). *Active Construction Contractors License Registry*. Salem, OR: Oregon Open Data Portal.

Pitchford, R. (1995). How liable should a lender be? The case of judgment-proof firms and environmental risk. *American Economic Review*, 85(5), 1171–1186.

Polinsky, A. M., & Shavell, S. (2000). The economic theory of public enforcement of law. *Journal of Economic Literature*, 38(1), 45–76.

Rambachan, A., & Roth, J. (2023). A more credible approach to parallel trends. *Review of Economic Studies*, 90(5), 2555–2591.

Roth, J., Sant'Anna, P. H. C., Bilinski, A., & Poe, J. (2023). What's trending in difference-in-differences? A synthesis of the recent econometrics literature. *Journal of Econometrics*, 235(2), 2218–2244.

Santos Silva, J. M. C., & Tenreyro, S. (2006). The log of gravity. *Review of Economics and Statistics*, 88(4), 641–658.

Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. *Journal of Pharmacokinetics and Biopharmaceutics*, 15(6), 657–680.

Shavell, S. (1982). Suit, settlement, and trial: A theoretical analysis under alternative methods for the allocation of legal costs. *Journal of Legal Studies*, 11(1), 55–81.

Shavell, S. (1984a). Liability for harm versus regulation of safety. *Journal of Legal Studies*, 13(2), 357–374.

Shavell, S. (1984b). A model of the optimal use of liability and safety regulation. *RAND Journal of Economics*, 15(2), 271–280.

Shavell, S. (1986). The judgment proof problem. *International Review of Law and Economics*, 6(1), 45–58.

Shavell, S. (2005). Minimum asset requirements and compulsory liability insurance as solutions to the judgment-proof problem. *RAND Journal of Economics*, 36(1), 63–77.

Spier, K. E. (2007). Litigation. In A. M. Polinsky & S. Shavell (Eds.), *Handbook of Law and Economics* (Vol. 1, pp. 259–342). Amsterdam: Elsevier.

Sun, L., & Abraham, S. (2021). Estimating dynamic treatment effects in event studies with heterogeneous treatment effects. *Journal of Econometrics*, 225(2), 175–199.

U.S. Bureau of Labor Statistics. (2026a). *Business Employment Dynamics (BED) Quarterly State Series, 2019–2026*. Washington, DC: U.S. Department of Labor.

U.S. Bureau of Labor Statistics. (2026b). *Quarterly Census of Employment and Wages (QCEW), State and County NAICS 236–238 Files, 2019–2026*. Washington, DC: U.S. Department of Labor.

U.S. Census Bureau. (2026). *Nonemployer Statistics (NES), 2019–2024*. Washington, DC: U.S. Department of Commerce.

Virginia Department of Professional and Occupational Regulation. (2024). *Virginia Contractor Transaction Recovery Fund Biennial Report*. Richmond, VA: Commonwealth of Virginia.

Washington State Department of Labor & Industries. (2026). *Construction Contractors Registration Universe (m8qx-ubtq) and Active Surety Bond Registry (bzff-4fmt)*. Olympia, WA: data.wa.gov.

Washington State Legislature. (2023). *Second Substitute House Bill 1534 (Chapter 213, Laws of 2023): Strengthening Protections for Consumers in the Construction Industry*. Olympia, WA.

Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, 1(6), 80–83.

Yang, S., & CompBond Research Desk. (2026). *CompBond Open Data Catalog: 50-State Statutory Commercial Surety Requirements (Version 2026.12.7)*. Open-data repository.
