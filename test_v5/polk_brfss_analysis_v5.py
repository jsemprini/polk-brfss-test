# %% [markdown]
# # Smoking and Quit Attempts in Polk County, Iowa — BRFSS 2011–2025 (final, v5)
#
# [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/jsemprini/polk-brfss-test/blob/main/final_v5/polk_brfss_analysis_v5.ipynb)
#
# **What this is.** The final analysis. Sections 1–11 are the v3 analysis (reproduced unchanged by audit_v4); its
# primary estimates are identical here. v5 adds four sections:
#
# | Section | Adds |
# |---|---|
# | 12 | Benchmarks against published estimates: Iowa BRFSS briefs (2022, 2023, by subgroup), other published state values, and NCI's model-based county estimates for 2021–2023 (both sexes, men, women) |
# | 13 | Sex-specific trends for Polk and its comparators: annual smoking, period estimates, slopes, the male–female gap, quit attempts and quit ratio by sex |
# | 14 | Sample sizes needed to stratify Polk results by sex within income, education and race/ethnicity (counts and planning calculations only; no intersectional estimates) |
# | 15 | Targeting matrix: Polk groups with high smoking, slow or stalled declines, or low quit attempts, and their share of Polk's smokers |
#
# **How to run.** Open in Google Colab (badge above) or Jupyter and *Run all*. In Colab the first cell clones the
# repository. Runtime is about two minutes. Tables go to `outputs/tables/` and figures to `outputs/figures/` inside
# this folder. The NCI reference values are in `reference/nci_sae_county_2021_2023.csv`; rows for other NCI periods
# can be appended there (Section 12 explains how) and are picked up automatically.
#
# All estimates use the BRFSS complex design (strata `_STSTR`, PSU `_PSU`, final weight `_LLCPWT`, or the
# questionnaire-version weight for the quit item where required), Taylor linearisation, and domain estimation on the
# full eligible design. Every estimator is written out in `brfss_polk.py` in this folder.

# %% [markdown]
# ## 1. Setup

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
REPO_URL = "https://github.com/jsemprini/polk-brfss-test.git"
if IN_COLAB and not Path("/content/polk-brfss-test").exists():
    subprocess.run(["git", "clone", "--depth", "1", REPO_URL, "/content/polk-brfss-test"], check=True)

def find_root(start: Path) -> Path:
    """Walk up from `start` to the folder that contains data/iadata11_main.csv."""
    for p in [start, *start.parents]:
        if (p / "data" / "iadata11_main.csv").exists():
            return p
    raise FileNotFoundError("Could not find the repository's data/ folder")

ROOT = find_root(Path("/content/polk-brfss-test") if IN_COLAB else Path.cwd())
# The analysis folder holds brfss_polk.py *and* reference/nci_sae_county_2021_2023.csv (works whatever it is named;
# older folders such as test_v3/ or audit_v4/ have no reference/ folder, so they are never picked by mistake).
def is_v5(p: Path) -> bool:
    return (p / "brfss_polk.py").exists() and (p / "reference" / "nci_sae_county_2021_2023.csv").exists()
CANDIDATES = [Path.cwd(), ROOT / "final_v5"] + sorted(p.parent for p in ROOT.glob("*/brfss_polk.py"))
HERE = next(p for p in CANDIDATES if is_v5(p))
DATA_DIR = ROOT / "data"
OUT = HERE / "outputs"
(OUT / "tables").mkdir(parents=True, exist_ok=True); (OUT / "figures").mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE))
print("Repository root:", ROOT, "| analysis folder:", HERE.name, "| data files:", len(list(DATA_DIR.glob("iadata*_main.csv"))))

# %%
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import brfss_polk as bp

warnings.filterwarnings("ignore", category=RuntimeWarning)
pd.set_option("display.max_columns", 40, "display.width", 200, "display.max_rows", 200)

def pct(x, nd=1):
    return "" if pd.isna(x) else f"{100 * x:.{nd}f}"

def save(df, name):
    df.to_csv(OUT / "tables" / f"{name}.csv", index=False)
    return df

POLK_BLUE, GREY, INK, INK2 = "#257de0", "#7a7a7a", "#191919", "#666666"
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "font.size": 10, "axes.edgecolor": "#c2c2c2",
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
    "grid.color": "#e7e7e7", "grid.linewidth": 0.8, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titleweight": "bold", "legend.frameon": False,
})
print("Lone-PSU handling:", bp.LONELY_PSU)

# %% [markdown]
# ## 2. Load the 15 yearly files

# %%
raw = bp.load_all(DATA_DIR)
print(raw.groupby("year").size().rename("respondents").to_frame().T)
print("Total respondents:", len(raw), "| all _STATE == 19:", bool((raw["_STATE"] == 19).all()),
      "| missing _LLCPWT:", int(raw["_LLCPWT"].isna().sum()))

# %% [markdown]
# ## 3. County of residence and its validation
#
# The numeric county code is hidden in the public files. County is rebuilt from the typed county name `CPCOUNTY`
# (spelling standardisation, aliases, fuzzy matching), accepting a match only when it agrees with the respondent's
# `_REGION` (`bp.assign_county`). Two rules are compared:
#
# * **permissive** (primary since v1): the first region-consistent candidate is accepted;
# * **conservative** (audit_v2 primary): an alias must resolve to exactly one region-consistent county, fuzzy matches
#   need similarity ≥ 0.85 with a 0.10 lead, and no prefix matching.
#
# **Validation (added in v3).** `_LLCPM13`, the "counties" raking margin used to build the weights, puts Polk in its
# own category in every year from 2013. The state builds it from its own county code, independently of `CPCOUNTY`.
# That gives a reference to measure how well each text rule finds Polk respondents (sensitivity) and how often a
# text-assigned Polk respondent really is in Polk's raking group (positive predictive value).

# %%
geo = bp.assign_county(raw)                                  # permissive (primary)
geo["polk_ref"] = bp.polk_reference(geo)
geo_cons = bp.assign_county(raw, rule="conservative")       # audit_v2 rule
geo_cons["polk_ref"] = geo["polk_ref"]

val = []
for lab, g in [("Permissive (primary)", geo), ("Conservative (audit_v2)", geo_cons)]:
    v = bp.county_validation(g)
    s = v.sum(numeric_only=True)
    val.append(dict(rule=lab, assigned_any_county_pct=100 * g.county_fips.notna().mean(),
                    polk_assigned_2011_2025=int(g.county_fips.eq(153).sum()),
                    reference_polk_2013_2025=int(s.reference_polk), true_pos=int(s.true_pos), false_pos=int(s.false_pos),
                    reference_unassigned=int(s.ref_unassigned), reference_other_county=int(s.ref_other_county),
                    sensitivity_pct=100 * s.true_pos / s.reference_polk, ppv_pct=100 * s.true_pos / s.assigned_polk,
                    min_year_sensitivity_pct=100 * v.sensitivity.min(), min_year_ppv_pct=100 * v.ppv.min()))
    save(v.assign(rule=lab), f"tableA3_polk_validation_by_year_{'permissive' if 'Perm' in lab else 'conservative'}")
validation = save(pd.DataFrame(val), "tableA3_polk_validation_summary")
validation.round(2)

# %% [markdown]
# Both rules are highly accurate for Polk. The conservative rule removes a handful of false positives but drops more
# true Polk respondents (e.g. "urbandale", "grimes", "clive", "pulk"), so the permissive rule stays primary
# and reports the conservative rule as a sensitivity (Section 10). Respondents the reference places in Polk but whose
# text could not be assigned are mostly refusals or "don't know" (the state imputes their county for weighting).

# %%
dropped = geo[(geo.county_fips.eq(153).fillna(False)) & ~(geo_cons.county_fips.eq(153).fillna(False))]
d13 = dropped[dropped.year >= 2013]
print("Polk under permissive but not conservative rule:", len(dropped),
      "| of those from 2013 on, inside the Polk raking group:", int(d13.polk_ref.eq(1).sum()), "of", len(d13))
print(dropped.county_text_norm.value_counts().head(10).to_dict())
crosswalk = (geo.groupby(["county_text_norm", "county_method", "county_name"], dropna=False)
                .size().rename("respondents").reset_index().sort_values("respondents", ascending=False))
save(crosswalk, "tableA1_county_text_crosswalk");

# %%
geo = bp.add_geography(geo)
by_year = pd.crosstab(geo["year"], geo["geo"])
by_year["% unassigned"] = (100 * geo.groupby("year")["county_fips"].apply(lambda s: s.isna().mean())).round(1)
save(by_year.reset_index(), "tableA2_respondents_by_geography_year")
by_year

# %% [markdown]
# **Geographic groups** (edit at the top of `brfss_polk.py`): Polk (153); nearby counties = Boone, Dallas, Jasper,
# Madison, Marion, Story, Warren; other metro counties = Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott,
# Woodbury (an analyst-defined comparison set, not an official classification); Iowa overall = every respondent.

# %% [markdown]
# ## 4. Harmonising outcomes and demographics
#
# **Quit-attempt crosswalk.** The wording is identical in every year — *"During the past 12 months, have you stopped
# smoking for one day or longer because you were trying to quit smoking?"* — and it is asked of current smokers
# (every day or some days). Only its location and variable name change:
#
# | Years | Variable | Questionnaire location | Asked of | Weight |
# |---|---|---|---|---|
# | 2011–2020 | `STOPSMK2` | CDC core, tobacco section | everyone | `_LLCPWT` |
# | 2021 | `SATQ21` | state-added tobacco cessation (questionnaire p. 16) | everyone | `_LLCPWT` |
# | 2022 | `SACUQ2` | state-added cigarette use, **Form A** (p. 21) | version 1 (QSTVER 11, 21) | `_LCPWTV1` |
# | 2023 | `SACUQ2` | state-added cigarette use (p. 12) | versions 1 and 2, **not** the single-version cell questionnaire (QSTVER 20) | combined version weights |
# | 2024 | `SACUQ2` | state-added tobacco, **Form B** (pp. 22–23) | version 2 (QSTVER 12, 22) | `_LCPWTV2` |
# | 2025 | `SATQ1` | state-added tobacco (p. 19) | everyone | `_LLCPWT` |
#
# In 2023 the combined weight follows the CDC approach for an item on more than one version:
# `_LCPWTVk × n_k / (n_1 + n_2)`. Respondents whose version did not carry the item leave the design (they are not
# "missing"). The 2021 move to a state-added section places the item later in the interview and coincides with the
# pandemic, so the series is modelled with a break at 2021 (Section 7).
#
# Other variables are harmonised as in v1: `_SMOKER3` (current/former/never), `_AGE_G`, sex (`SEX`/`SEX1`/`_SEX`),
# race/ethnicity (`_RACEGR2`/`_RACEGR3`/`_RACEGR4`), income (`INCOME2` → `INCOME3`, nominal dollars, non-response
# kept as a category), `_EDUCAG`, frequent mental distress (`MENTHLTH` ≥ 14 days), menthol (`MENTCIGS`, 2023 only).

# %%
df = bp.design_columns(bp.harmonize(geo))
dq = bp.quit_frame(df)                          # quit-attempt design frame (version-weighted)
inv = []
for yr in bp.YEARS:
    a = df[df.year == yr]; q = dq[dq.year == yr]
    elig = q[q.current_smoker == 1]
    miss = elig.quit_attempt.isna()
    inv.append(dict(year=yr, source=bp.QUIT_SOURCE[yr], respondents=len(a), on_item_version=len(q),
                    current_smokers_asked=len(elig), valid=int((~miss).sum()), response_pct=100 * (~miss).mean(),
                    missing=int(miss.sum()), missing_from_breakoffs=int((miss & ~elig.complete_interview).sum())))
quit_inventory = save(pd.DataFrame(inv), "table0_quit_item_inventory")
quit_inventory.round(1)

# %% [markdown]
# After 2020 about 5–10% of eligible smokers have no answer, against under 1% before. Nearly all of them are
# **partial-complete interviews** (`DISPCODE` 1200) that ended before the state-added section, not refusals of the
# item. Section 10 shows that reweighting for this breakoff leaves the estimates unchanged.

# %% [markdown]
# ## 5. Study population (Table 1)

# %%
ALL = bp.YEARS
pool = bp.pooled(df, ALL)
masks = bp.geo_masks(pool)
rows = []
for g, m in masks.items():
    rows.append(dict(geo=g, variable="Respondents (unweighted n)", level="", value=f"{int(m.sum()):,}"))
    rows.append(dict(geo=g, variable="Adults represented per year (weighted)", level="", value=f"{pool.loc[m, 'w'].sum():,.0f}"))
    for var in ["age_group", "sex", "race_eth", "income", "education"]:
        sub = pool.loc[m & pool[var].notna().to_numpy()]
        shares = sub.groupby(var)["w"].sum() / sub["w"].sum()
        for lev, s in shares.items():
            rows.append(dict(geo=g, variable=var, level=lev, value=pct(s)))
table1 = pd.DataFrame(rows).pivot_table(index=["variable", "level"], columns="geo", values="value", aggfunc="first")[bp.GEO_ORDER]
save(table1.reset_index(), "table1_study_population")
table1

# %% [markdown]
# ## 6. Annual estimates by geography (Tables 2–4, Figures 1–3)
#
# Weighted prevalence with logit-transformed 95% CIs, unweighted percentages, n, Kish effective n, and a reliability
# flag (n < 50, effective n < 50 or RSE > 30%; an analyst rule, not an official standard).

# %%
def annual_table(frame, y, years, adjust_too=False):
    t = bp.annual_estimates(frame, y, years=years)
    raw_pct, neff = [], []
    for yr in years:
        d = frame[frame.year == yr]
        for g, m in bp.geo_masks(d).items():
            v = d.loc[m, y].dropna()
            r = bp.domain_mean(d, y, m)
            raw_pct.append(dict(year=yr, geo=g, unweighted=v.mean(), neff=r["neff"]))
    t = t.merge(pd.DataFrame(raw_pct), on=["year", "geo"])
    if adjust_too:
        a = bp.annual_estimates(frame, y, years=years, adjust=True)[["year", "geo", "est", "lo", "hi"]]
        t = t.merge(a.rename(columns={"est": "age_adj", "lo": "age_adj_lo", "hi": "age_adj_hi"}), on=["year", "geo"])
    return t

smk = save(annual_table(df, "current_smoker", ALL, adjust_too=True), "table2_smoking_annual")
qa = save(annual_table(dq, "quit_attempt", ALL), "table3_quit_attempt_annual")
qr = save(annual_table(df, "former_among_ever", ALL), "table4_quit_ratio_annual")

def cells(t):
    return t.assign(cell=t.est.map(pct) + " (" + t.lo.map(pct) + "–" + t.hi.map(pct) + ")" + np.where(t.flag, "*", "")
                    ).pivot(index="year", columns="geo", values="cell")[bp.GEO_ORDER]
print("Table 2. Current smoking, weighted % (95% CI)"); cells(smk)

# %%
print("Table 3. Past-year quit attempt among current smokers, weighted % (95% CI); * = less reliable")
cells(qa)

# %%
print("Table 4. Quit ratio (former ÷ ever smokers), weighted % (95% CI)"); cells(qr)

# %%
def trend_panels(t, title, ylab, fname, ylim=None, brk=False):
    comps = ["Nearby counties", "Other metro counties", "Iowa overall"]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    p = t[t.geo == "Polk County"]
    for ax, c in zip(axes, comps):
        q = t[t.geo == c]
        if brk:
            ax.axvline(2020.5, color="#c2c2c2", lw=1, ls="--")
            ax.text(2020.6, (ylim[1] - 4) if ylim else 0, "item moves to\nstate-added section", fontsize=7.5, color=INK2, va="top")
        for s, col, lab in [(q, GREY, c), (p, POLK_BLUE, "Polk County")]:
            for seg in ([s[s.year <= 2020], s[s.year >= 2021]] if brk else [s]):
                ax.fill_between(seg.year, 100 * seg.lo, 100 * seg.hi, color=col, alpha=0.15, lw=0)
                ax.plot(seg.year, 100 * seg.est, color=col, lw=2, marker="o", ms=4)
        ax.set_title(f"Polk vs {c.lower() if c != 'Iowa overall' else 'Iowa overall'}", loc="left")
        ax.set_xticks(range(2011, 2026, 2))
        ax.legend(handles=[Line2D([], [], color=GREY, lw=2, marker="o", label=c),
                           Line2D([], [], color=POLK_BLUE, lw=2, marker="o", label="Polk County")], loc="lower left", fontsize=9)
        if ylim: ax.set_ylim(*ylim)
    axes[0].set_ylabel(ylab)
    fig.suptitle(title, x=0.01, ha="left", fontsize=13, fontweight="bold", color=INK)
    fig.text(0.01, -0.02, "Source: Iowa BRFSS public-use files, weighted; 95% CIs by Taylor linearisation.", fontsize=8, color=INK2)
    fig.tight_layout(); fig.savefig(OUT / "figures" / fname, bbox_inches="tight"); plt.show()

p0 = smk[(smk.geo == "Polk County") & (smk.year == 2011)].est.item(); p1 = smk[(smk.geo == "Polk County") & (smk.year == 2025)].est.item()
trend_panels(smk, f"Figure 1. Adult smoking in Polk County fell from {pct(p0)}% (2011) to {pct(p1)}% (2025)",
             "Current smokers (% of adults)", "fig1_smoking_trends.png", (0, 30))

# %%
trend_panels(qa, "Figure 2. Quit attempts among current smokers, 2011–2025: statewide step down at 2021, when the item moved",
             "Made a quit attempt (% of current smokers)", "fig2_quit_attempt_trends.png", (15, 85), brk=True)

# %%
trend_panels(qr, "Figure 3. Quit ratio (former ÷ ever smokers), 2011–2025",
             "Former smokers (% of ever smokers)", "fig3_quit_ratio_trends.png", (40, 85))

# %% [markdown]
# ## 7. Trends, the 2021 break, and Polk-vs-comparator differences (Table 5)
#
# * **Smoking and quit ratio:** survey-weighted linear probability model `y ~ year` on pooled years (slope in
#   percentage points per year), and Polk-minus-comparator slope differences from `y ~ year + Polk + Polk×year`
#   (rest of Iowa = everyone not assigned to Polk; a second comparator uses only known other counties).
# * **Quit attempts:** a **segmented** model `y ~ year + post2021 + post2021×(year−2021)`, giving the slope before 2021,
#   the level shift at 2021 and the slope after. A single straight line through 2011–2025 is shown for comparison,
#   because it reads the 2021 step as a trend.
#
# Non-significant differences are reported as "not detected", not as equality.

# %%
GEO_F = {
    "Polk County": lambda x: (x.geo == "Polk County").to_numpy(),
    "Nearby counties": lambda x: (x.geo == "Nearby counties").to_numpy(),
    "Other metro counties": lambda x: (x.geo == "Other metro counties").to_numpy(),
    "Iowa overall": lambda x: np.ones(len(x), bool),
    "Rest of Iowa (not assigned to Polk)": lambda x: (x.geo != "Polk County").to_numpy(),
    "Known other Iowa counties": lambda x: ((x.geo != "Polk County") & x.county_fips.notna()).to_numpy(),
}
rows = []
for oname, frame, y, (pa, pb) in [("Current smoking", df, "current_smoker", ([2011, 2012, 2013], [2023, 2024, 2025])),
                                   ("Quit ratio", df, "former_among_ever", ([2011, 2012, 2013], [2023, 2024, 2025]))]:
    for g, f in GEO_F.items():
        s = bp.trend_slope(frame, y, f, ALL); c = bp.change_between(frame, y, f, pa, pb)
        row = dict(outcome=oname, geo=g, start_pct=100 * c["est1"], end_pct=100 * c["est2"], change_pp=100 * c["diff"],
                   change_lo=100 * c["lo"], change_hi=100 * c["hi"], change_p=c["p"],
                   slope_pp_per_yr=s["slope_pp"], slope_lo=s["lo_pp"], slope_hi=s["hi_pp"], slope_p=s["p"])
        if g not in ("Polk County", "Iowa overall"):
            dv = bp.divergence(frame, y, GEO_F["Polk County"], f, ALL)
            row.update(polk_minus_comp_slope=dv["diff_slope_pp"], div_lo=dv["lo_pp"], div_hi=dv["hi_pp"], div_p=dv["p"])
        rows.append(row)
table5 = save(pd.DataFrame(rows), "table5_trend_tests")
table5.round(3)

# %%
rows = []
for g, f in GEO_F.items():
    seg = bp.segmented_trend(dq, "quit_attempt", f)
    rows.append(dict(geo=g,
                     single_line_slope_pp=100 * seg.loc["single_linear_slope", "coef"], single_line_p=seg.loc["single_linear_slope", "p"],
                     pre2021_slope_pp=100 * seg.loc["year_c", "coef"], pre_lo=100 * seg.loc["year_c", "lo"], pre_hi=100 * seg.loc["year_c", "hi"], pre_p=seg.loc["year_c", "p"],
                     shift_2021_pp=100 * seg.loc["post", "coef"], shift_lo=100 * seg.loc["post", "lo"], shift_hi=100 * seg.loc["post", "hi"], shift_p=seg.loc["post", "p"],
                     post2021_slope_pp=100 * seg.loc["post_slope", "coef"], slope_change_p=seg.loc["post_x_year", "p"]))
table5q = save(pd.DataFrame(rows), "table5q_quit_attempt_segmented_trend")
table5q.round(3)

# %% [markdown]
# Statewide, quit attempts drift down slowly before 2021, drop by about 6 points at 2021, and do not keep falling
# afterwards. A step of that size in the year the item moved (and the first pandemic-era state-added fielding) cannot
# be separated from a real change with these data. Comparisons that span 2021 should therefore carry that caveat.
# Within-period comparisons do not depend on it:

# %%
PERIODS = {"2011–2015": list(range(2011, 2016)), "2016–2020": list(range(2016, 2021)), "2021–2025": list(range(2021, 2026))}
rows = []
for oname, frame, y in [("Current smoking", df, "current_smoker"), ("Quit attempt", dq, "quit_attempt"), ("Quit ratio", df, "former_among_ever")]:
    for plab, pyrs in PERIODS.items():
        for g in ["Polk County", "Nearby counties", "Other metro counties", "Iowa overall"]:
            r = bp.period_estimate(frame, y, GEO_F[g], pyrs); lo, hi = bp.logit_ci(r["est"], r["se"])
            rows.append(dict(outcome=oname, period=plab, geo=g, est_pct=100 * r["est"], lo=100 * float(lo), hi=100 * float(hi),
                             n=r["n"], neff=r["neff"], flag=bp.flag(r["n"], r["se"], r["est"], neff=r["neff"])))
        if y == "current_smoker":
            for g in ["Polk County", "Nearby counties", "Other metro counties", "Iowa overall"]:
                a = bp.period_estimate(frame, y, GEO_F[g], pyrs, adjust=True); lo, hi = bp.logit_ci(a["est"], a["se"])
                rows.append(dict(outcome="Current smoking, age-adjusted", period=plab, geo=g, est_pct=100 * a["est"],
                                 lo=100 * float(lo), hi=100 * float(hi), n=a["n"], neff=a["neff"], flag=False))
periods = save(pd.DataFrame(rows), "table5b_period_estimates")
periods.pivot_table(index=["outcome", "geo"], columns="period", values="est_pct").round(1)

# %%
# Polk minus comparator, by period (single linearised contrast; covariance-aware)
df["polk_vs_rest"] = np.where(df.geo == "Polk County", "Polk", np.where(df.county_fips.notna(), "Known other county", "Unknown county"))
dq["polk_vs_rest"] = np.where(dq.geo == "Polk County", "Polk", np.where(dq.county_fips.notna(), "Known other county", "Unknown county"))
everyone = lambda x: np.ones(len(x), bool)
rows = []
for oname, frame, y in [("Current smoking", df, "current_smoker"), ("Quit attempt", dq, "quit_attempt"), ("Quit ratio", df, "former_among_ever")]:
    for plab, pyrs in PERIODS.items():
        for comp in ["Known other county"]:
            g = bp.gap(frame, y, "polk_vs_rest", "Polk", comp, everyone, pyrs)
            rows.append(dict(outcome=oname, period=plab, comparator="Known other Iowa counties", polk_pct=100 * g["est_a"],
                             comp_pct=100 * g["est_b"], diff_pp=100 * g["diff"], lo=100 * g["lo"], hi=100 * g["hi"]))
        for comp_geo in ["Nearby counties", "Other metro counties"]:
            g = bp.gap(frame, y, "geo", "Polk County", comp_geo, everyone, pyrs)
            rows.append(dict(outcome=oname, period=plab, comparator=comp_geo, polk_pct=100 * g["est_a"],
                             comp_pct=100 * g["est_b"], diff_pp=100 * g["diff"], lo=100 * g["lo"], hi=100 * g["hi"]))
contrasts = save(pd.DataFrame(rows), "table5c_polk_contrasts_by_period")
contrasts.round(1)

# %% [markdown]
# ## 8. Disparities within Polk County (Tables 6–9, Figures 4–6)
#
# Five-year pooled periods (weights ÷ number of years, year-specific strata). Gap tests give the absolute gap between
# a group and its reference (covariance-aware SE), the ratio, and the change in the gap between 2011–2015 and
# 2021–2025 with an unadjusted p and a Benjamini–Hochberg q within each outcome (exploratory family of seven).
# Quit-attempt gaps span the 2021 instrument change; differences between groups within a period do not.

# %%
polk = GEO_F["Polk County"]
BY = {"race_eth": "Race/ethnicity", "income": "Household income", "education": "Education",
      "age_group": "Age", "sex": "Sex", "freq_mental_distress": "Frequent mental distress"}
LEVEL_ORDER = {
    "race_eth": ["White, non-Hispanic", "Black, non-Hispanic", "Hispanic", "Other/multiracial, non-Hispanic"],
    "income": ["<$25k", "$25k-<50k", "$50k-<75k", "$75k+", "Not reported"],
    "education": ["Less than high school", "High school graduate", "Some college", "College graduate"],
    "age_group": ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"],
    "sex": ["Male", "Female"], "freq_mental_distress": ["14+ days", "0-13 days"],
}
def sub_tables(frame, y, periods, adjust=False):
    out = pd.concat([bp.subgroup_table(frame, y, v, polk, periods, adjust=adjust) for v in BY], ignore_index=True)
    neff = []
    for r in out.itertuples():
        d = bp.pooled(frame, periods[r.period]); m = polk(d) & (d[r.variable] == r.level).to_numpy()
        neff.append(bp.domain_mean(d, y, m)["neff"])
    out["neff"] = neff
    out["flag"] = [bp.flag(n, se, est, neff=ne) for n, se, est, ne in zip(out.n, out.se, out.est, out.neff)]
    out["order"] = [LEVEL_ORDER[v].index(l) for v, l in zip(out.variable, out.level)]
    return out.sort_values(["variable", "order", "period"]).drop(columns="order")

sub_smk = save(sub_tables(df, "current_smoker", PERIODS), "table6_polk_smoking_by_subgroup")
sub_qa = save(sub_tables(dq, "quit_attempt", PERIODS), "table7_polk_quit_attempt_by_subgroup")
sub_qr = save(sub_tables(df, "former_among_ever", PERIODS), "table8_polk_quit_ratio_by_subgroup")
sub_smk_adj = save(sub_tables(df, "current_smoker", PERIODS, adjust=True), "table6b_polk_smoking_by_subgroup_age_adjusted")

def wide(t):
    t = t.assign(cell=t.est.map(pct) + np.where(t.flag, "*", "") + " [" + t.n.astype(str) + "]")
    return t.pivot_table(index=["variable", "level"], columns="period", values="cell", aggfunc="first", sort=False)
print("Table 6. Polk current smoking by subgroup, weighted % [n]  (* = less reliable)"); wide(sub_smk)

# %%
print("Table 7. Polk quit attempts among current smokers by subgroup, weighted % [n smokers]"); wide(sub_qa)

# %%
print("Table 8. Polk quit ratio by subgroup, weighted % [n ever smokers]"); wide(sub_qr)

# %%
GAPS = [("race_eth", "Black, non-Hispanic", "White, non-Hispanic"), ("race_eth", "Hispanic", "White, non-Hispanic"),
        ("income", "<$25k", "$75k+"), ("education", "Less than high school", "College graduate"),
        ("freq_mental_distress", "14+ days", "0-13 days"), ("sex", "Male", "Female"), ("age_group", "45-54", "18-24")]
P1, P3 = PERIODS["2011–2015"], PERIODS["2021–2025"]
rows = []
for frame, y, ylab in [(df, "current_smoker", "Current smoking"), (df, "former_among_ever", "Quit ratio"), (dq, "quit_attempt", "Quit attempt")]:
    for by, a, b in GAPS:
        g = bp.gap_change(frame, y, by, a, b, polk, P1, P3)
        rows.append(dict(outcome=ylab, comparison=f"{a} vs {b}",
                         gap1_pp=100 * g["gap1"], gap1_lo=100 * (g["gap1"] - 1.96 * g["gap1_se"]), gap1_hi=100 * (g["gap1"] + 1.96 * g["gap1_se"]),
                         gap2_pp=100 * g["gap2"], gap2_lo=100 * (g["gap2"] - 1.96 * g["gap2_se"]), gap2_hi=100 * (g["gap2"] + 1.96 * g["gap2_se"]),
                         ratio1=g["ratio1"], ratio2=g["ratio2"], change_in_gap_pp=100 * g["change"],
                         change_lo=100 * g["lo"], change_hi=100 * g["hi"], change_p=g["p"],
                         small_n=min(g["n_a1"], g["n_b1"], g["n_a2"], g["n_b2"]) < 50))
table9 = pd.DataFrame(rows)
table9["change_q_BH"] = table9.groupby("outcome").change_p.transform(lambda s: bp.bh(s.to_numpy()))
save(table9, "table9_polk_disparity_gaps")
table9.round(3)

# %%
def dumbbell(t, pa, pb, title, xlab, fname, note=""):
    t = t[t.period.isin([pa, pb])]
    vars_ = [v for v in BY if v in t.variable.unique()]
    y = 0
    fig, ax = plt.subplots(figsize=(9, 0.32 * (len(t) / 2 + 2 * len(vars_)) + 1))
    for v in vars_:
        ax.text(-0.01, y, BY[v], transform=ax.get_yaxis_transform(), ha="right", va="center", fontweight="bold", color=INK, fontsize=9.5)
        y += 1
        for lev in LEVEL_ORDER[v]:
            r = t[(t.variable == v) & (t.level == lev)].set_index("period")
            if r.empty or pa not in r.index or pb not in r.index: continue
            a, b = r.loc[pa], r.loc[pb]
            ax.plot([100 * a.est, 100 * b.est], [y, y], color="#c2c2c2", lw=2, zorder=1)
            for rr, col in [(a, "#9dc8f7"), (b, POLK_BLUE)]:
                ax.scatter(100 * rr.est, y, s=55, zorder=3, color="white" if rr.flag else col, edgecolor=col, lw=1.8)
            ax.text(-0.01, y, lev, transform=ax.get_yaxis_transform(), ha="right", va="center", color=INK2, fontsize=9)
            y += 1
        y += 0.5
    ax.set_ylim(y, -1); ax.set_yticks([]); ax.set_xlabel(xlab); ax.grid(axis="y", visible=False)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color="#9dc8f7", ms=8, label=pa),
                       Line2D([], [], marker="o", ls="", color=POLK_BLUE, ms=8, label=pb),
                       Line2D([], [], marker="o", ls="", mfc="white", mec=GREY, ms=8, label="Less reliable")], loc="lower right", fontsize=9)
    fig.suptitle(title, x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
    fig.text(0.01, -0.01, "Source: Iowa BRFSS, Polk County respondents; pooled 5-year periods, weighted. " + note, fontsize=8, color=INK2)
    fig.tight_layout(); fig.savefig(OUT / "figures" / fname, bbox_inches="tight"); plt.show()

dumbbell(sub_smk, "2011–2015", "2021–2025", "Figure 4. Polk smoking by subgroup: lower in most groups; Black adults' estimate little changed",
         "Current smokers (% of adults)", "fig4_polk_smoking_by_subgroup.png")

# %%
dumbbell(sub_qa, "2011–2015", "2021–2025", "Figure 5. Polk quit attempts by subgroup (current smokers)",
         "Made a past-year quit attempt (% of current smokers)", "fig5_polk_quit_attempt_by_subgroup.png",
         note="The item moved to a state-added section in 2021; compare groups within a period.")

# %%
dumbbell(sub_qr, "2011–2015", "2021–2025", "Figure 6. Polk quit ratio by subgroup (a stock measure, not a quit-success rate)",
         "Former smokers (% of ever smokers)", "fig6_polk_quit_ratio_by_subgroup.png")

# %% [markdown]
# ## 9. Who are Polk County's smokers? (Table 10) and menthol context

# %%
recent = bp.pooled(df, PERIODS["2021–2025"])
pm = polk(recent)
tot = bp.domain_total(recent, "current_smoker", pm)
print(f"Weighted adult smokers among text-assigned Polk respondents, average year 2021–2025: {tot['est']:,.0f} "
      f"(95% CI {tot['est'] - 1.96 * tot['se']:,.0f}–{tot['est'] + 1.96 * tot['se']:,.0f}); "
      "about 5% of true Polk respondents are unassigned, so this undercounts.")
rows = []
for v in BY:
    sm = recent[pm & (recent.current_smoker == 1).to_numpy() & recent[v].notna().to_numpy()]
    ad = recent[pm & recent.current_smoker.notna().to_numpy() & recent[v].notna().to_numpy()]
    share_sm = sm.groupby(v)["w"].sum() / sm["w"].sum(); share_ad = ad.groupby(v)["w"].sum() / ad["w"].sum()
    for lev in LEVEL_ORDER[v]:
        if lev not in share_ad: continue
        prev = sub_smk[(sub_smk.variable == v) & (sub_smk.level == lev) & (sub_smk.period == "2021–2025")].est.item()
        rows.append(dict(variable=BY[v], level=lev, share_of_adults=100 * share_ad.get(lev, 0),
                         share_of_smokers=100 * share_sm.get(lev, 0), prevalence=100 * prev))
table10 = save(pd.DataFrame(rows), "table10_polk_smoker_profile_2021_2025")
table10.round(1)

# %%
y23 = df[df.year == 2023]
rows = []
for lab, m in [("Iowa, all smokers", np.ones(len(y23), bool)),
               ("Iowa, White non-Hispanic smokers", (y23.race_eth == "White, non-Hispanic").to_numpy()),
               ("Iowa, Black non-Hispanic smokers", (y23.race_eth == "Black, non-Hispanic").to_numpy()),
               ("Iowa, Hispanic smokers", (y23.race_eth == "Hispanic").to_numpy()),
               ("Polk County, all smokers", (y23.geo == "Polk County").to_numpy())]:
    r = bp.domain_mean(y23, "menthol", m); lo, hi = bp.logit_ci(r["est"], r["se"])
    rows.append(dict(group=lab, n=r["n"], neff=r["neff"], menthol_pct=100 * r["est"], lo=100 * float(lo), hi=100 * float(hi),
                     flag=bp.flag(r["n"], r["se"], r["est"], neff=r["neff"])))
save(pd.DataFrame(rows), "table10b_menthol_2023").round(1)

# %% [markdown]
# ## 10. Sensitivity analyses (Table 11)
#
# Main quantities: Polk smoking 2021–2025 and Polk quit attempts 2021–2025, plus the statewide 2021 level shift.

# %%
def polk_pair(frame_s, frame_q, label, years=PERIODS["2021–2025"], polk_fn=polk):
    s = bp.period_estimate(frame_s, "current_smoker", polk_fn, years); q = bp.period_estimate(frame_q, "quit_attempt", polk_fn, years)
    return dict(analysis=label, years=f"{years[0]}–{years[-1]}", polk_smoking_pct=100 * s["est"], smoking_se=100 * s["se"],
                polk_quit_attempt_pct=100 * q["est"], quit_se=100 * q["se"], n_smoking=s["n"], n_quit=q["n"])

rows = [polk_pair(df, dq, "Primary (permissive county rule, version weights)")]
cons = bp.design_columns(bp.harmonize(bp.add_geography(geo_cons)))
rows.append(polk_pair(cons, bp.quit_frame(cons), "Conservative county rule (audit_v2)"))
ex = geo.copy(); ex.loc[~ex.county_method.eq("exact"), "county_fips"] = pd.NA
exf = bp.design_columns(bp.harmonize(bp.add_geography(ex))); rows.append(polk_pair(exf, bp.quit_frame(exf), "Exact county names only"))
ref_fn = lambda x: x.polk_ref.eq(1).to_numpy()
rows.append(polk_pair(df, dq, "Polk = county raking group (_LLCPM13)", polk_fn=ref_fn))
for yrs in [list(range(2013, 2016))]:
    rows.append(polk_pair(df, dq, "Primary, 2013–2015", years=yrs))
    rows.append(polk_pair(df, dq, "Polk = county raking group, 2013–2015", years=yrs, polk_fn=ref_fn))
rows.append(polk_pair(df, bp.quit_frame(df, weight_rule="naive"), "Quit item weighted with _LLCPWT in every year"))
# 2023 with plain _LLCPWT on the version 1+2 sample (audit_v2 choice)
alt = df.copy(); m23 = alt.year.eq(2023) & alt.w_quit.gt(0); alt.loc[m23, "w_quit"] = alt.loc[m23, "_LLCPWT"]
rows.append(polk_pair(df, bp.quit_frame(alt), "2023 quit item with _LLCPWT instead of combined version weights"))
bp.LONELY_PSU = "certainty"; r = polk_pair(df, dq, "Lone-PSU strata as certainty units (v1)"); bp.LONELY_PSU = "adjust"; rows.append(r)
# Breakoff reweighting: within year x age x sex x education cells, scale respondent weights to all eligible smokers
rw = dq.copy()
cell = rw.year.astype(str) + "|" + rw.age_g.astype(str) + "|" + rw.sex.astype(str) + "|" + rw.education.astype(str)
el = rw.current_smoker.eq(1); resp = el & rw.quit_attempt.notna()
fac = (rw[el].groupby(cell[el]).w.sum() / rw[resp].groupby(cell[resp]).w.sum()).replace(np.inf, np.nan)
rw.loc[resp, "w"] = rw.loc[resp, "w"] * cell[resp].map(fac).fillna(1.0)
rows.append(polk_pair(df, rw, "Quit item reweighted for interview breakoff"))
comp = df[df.complete_interview]; rows.append(polk_pair(comp, bp.quit_frame(comp), "Complete interviews only (DISPCODE 1100)"))
table11 = save(pd.DataFrame(rows), "table11_sensitivity")
table11.round(2)

# %%
rows = []
for lab, frame in [("All interviews", dq), ("Complete interviews only", bp.quit_frame(df[df.complete_interview])),
                   ("Reweighted for breakoff", rw), ("_LLCPWT in every year", bp.quit_frame(df, weight_rule="naive"))]:
    seg = bp.segmented_trend(frame, "quit_attempt", GEO_F["Iowa overall"])
    rows.append(dict(analysis=lab, pre2021_slope_pp=100 * seg.loc["year_c", "coef"], shift_2021_pp=100 * seg.loc["post", "coef"],
                     shift_lo=100 * seg.loc["post", "lo"], shift_hi=100 * seg.loc["post", "hi"], shift_p=seg.loc["post", "p"],
                     post2021_slope_pp=100 * seg.loc["post_slope", "coef"]))
save(pd.DataFrame(rows), "table11b_quit_break_sensitivity").round(3)

# %% [markdown]
# ## 11. Validation
#
# The linearisation estimator against the independent `samplics` package (lone-PSU strata removed in both for
# this comparison, as `samplics` drops them). Comparisons with published estimates are in Section 12.

# %%
try:
    try:
        import samplics  # noqa
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "samplics"], check=True)
    from samplics.estimation import TaylorEstimator
    from samplics.utils.types import PopParam
    checks = []
    bp.LONELY_PSU = "certainty"
    for yr, var, frame in [(2011, "current_smoker", df), (2019, "quit_attempt", dq), (2022, "quit_attempt", dq),
                           (2023, "quit_attempt", dq), (2024, "quit_attempt", dq), (2025, "current_smoker", df)]:
        x = frame[frame.year == yr]
        x = x[x.groupby("stratum").psu.transform("size") > 1]
        m = (x.geo == "Polk County").to_numpy()
        mine = bp.domain_mean(x, var, m)
        est = TaylorEstimator(PopParam.mean)
        est.estimate(y=x[var].fillna(0).to_numpy(), samp_weight=x.w.to_numpy(), stratum=x.stratum.to_numpy(), psu=x.psu.to_numpy(),
                     domain=np.where(m & x[var].notna().to_numpy(), "polk", "other"), remove_nan=False)
        checks.append(dict(year=yr, outcome=var, est_mine=mine["est"], est_samplics=est.point_est["polk"],
                           se_mine=mine["se"], se_samplics=est.stderror["polk"]))
    bp.LONELY_PSU = "adjust"
    val = pd.DataFrame(checks); val["max_abs_diff"] = np.maximum(abs(val.est_mine - val.est_samplics), abs(val.se_mine - val.se_samplics))
    save(val, "tableA4_samplics_validation"); display(val.round(6))
except Exception as e:  # pragma: no cover
    bp.LONELY_PSU = "adjust"; print("samplics validation skipped:", e)

# %% [markdown]
# ## 12. Benchmarks against published estimates
#
# ### 12a. Iowa BRFSS publications
#
# The Iowa Department of Health and Human Services publishes direct BRFSS estimates from the same files. The 2022 and
# 2023 *Iowa BRFSS Brief* report current smoking by sex, age, race/ethnicity, education and income, and the share of
# smokers who tried to quit. Each published value is recomputed here with the brief's own groupings (seven age
# groups from `_AGEG5YR`, five race groups from `_RACEGR4`/`_RACEGR3`, income bands from `INCOME3`).

# %%
SRC = {
    "brief22": "Iowa HHS, Iowa BRFSS Brief: 2022 Survey Findings (Nov 2023)",
    "brief23": "Iowa HHS, Iowa BRFSS Brief: 2023 Survey Findings (Jan 2025)",
    "idph_tob": "Iowa Dept. of Public Health, adult tobacco use brief (BRFSS 2011-2018)",
    "idph15": "Iowa Dept. of Public Health (2015)",
    "ahr24": "America's Health Rankings, Smoking in Iowa (BRFSS 2024)",
}
PUBLISHED = {
    2022: {"Total": 14.7, "Female": 12.9, "Male": 16.6, "Hispanic": 12.2, "Black NH": 15.8, "White NH": 14.9, "Other NH": 9.2,
           "Multiracial NH": 26.5, "18-24": 8.0, "25-34": 17.7, "35-44": 19.3, "45-54": 18.1, "55-64": 19.7, "65-74": 11.4,
           "75+": 4.7, "Less than HS": 25.6, "HS/GED": 19.8, "Some post-HS": 15.6, "College graduate": 4.8, "<$15k": 37.0,
           "$15-25k": 24.9, "$25-35k": 20.0, "$35-50k": 14.6, "$50-75k": 15.6, "$75k+": 8.9},
    2023: {"Total": 13.7, "Female": 12.6, "Male": 14.9, "Hispanic": 10.4, "Black NH": 23.8, "White NH": 13.6, "Other NH": 10.8,
           "Multiracial NH": 13.7, "18-24": 6.4, "25-34": 15.4, "35-44": 16.6, "45-54": 19.9, "55-64": 18.3, "65-74": 12.1,
           "75+": 4.5, "Less than HS": 24.6, "HS/GED": 18.1, "Some post-HS": 14.3, "College graduate": 5.1, "<$15k": 29.7,
           "$15-25k": 22.7, "$25-35k": 20.5, "$35-50k": 15.5, "$50-75k": 14.0, "$75-100k": 11.5, "$100k+": 7.7},
}

def brief_groups(d, yr):
    race = d["_RACEGR4"] if yr == 2022 else d["_RACEGR3"]
    a5, i3, ed = d["_AGEG5YR"], d["INCOME3"], d["_EDUCAG"]
    g = {"Total": pd.Series(True, index=d.index), "Female": d.sex.eq("Female"), "Male": d.sex.eq("Male"),
         "Hispanic": race.eq(5), "Black NH": race.eq(2), "White NH": race.eq(1), "Other NH": race.eq(3), "Multiracial NH": race.eq(4),
         "18-24": a5.eq(1), "25-34": a5.isin([2, 3]), "35-44": a5.isin([4, 5]), "45-54": a5.isin([6, 7]), "55-64": a5.isin([8, 9]),
         "65-74": a5.isin([10, 11]), "75+": a5.isin([12, 13]), "Less than HS": ed.eq(1), "HS/GED": ed.eq(2),
         "Some post-HS": ed.eq(3), "College graduate": ed.eq(4), "<$15k": i3.isin([1, 2]), "$15-25k": i3.isin([3, 4]),
         "$25-35k": i3.eq(5), "$35-50k": i3.eq(6), "$50-75k": i3.eq(7), "$75k+": i3.isin([8, 9, 10, 11]),
         "$75-100k": i3.eq(8), "$100k+": i3.isin([9, 10, 11])}
    return {k: v.fillna(False).to_numpy(bool) for k, v in g.items()}

rows = []
for yr, vals in PUBLISHED.items():
    d = df[df.year == yr]; G = brief_groups(d, yr)
    for grp, val in vals.items():
        r = bp.domain_mean(d, "current_smoker", G[grp]); lo, hi = bp.logit_ci(r["est"], r["se"])
        rows.append(dict(year=yr, measure="Current smoking", group=grp, published=val, ours=round(100 * r["est"], 1),
                         ours_lo=round(100 * float(lo), 1), ours_hi=round(100 * float(hi), 1), source=SRC[f"brief{str(yr)[2:]}"]))
# Other published state values
iowa = smk[smk.geo == "Iowa overall"].set_index("year")
for yr, val, src in [(2011, 20.1, "idph_tob"), (2015, 18.1, "idph15"), (2018, 16.6, "idph_tob"), (2024, 12.9, "ahr24")]:
    rows.append(dict(year=yr, measure="Current smoking", group="Total", published=val, ours=round(100 * iowa.loc[yr, "est"], 1),
                     ours_lo=round(100 * iowa.loc[yr, "lo"], 1), ours_hi=round(100 * iowa.loc[yr, "hi"], 1), source=SRC[src]))
# Quit attempts (share of current smokers who tried to quit for a day or longer)
qiowa = qa[qa.geo == "Iowa overall"].set_index("year")
for yr, val in [(2022, 43.8), (2023, 47.2)]:
    rows.append(dict(year=yr, measure="Quit attempt (current smokers)", group="Total", published=val,
                     ours=round(100 * qiowa.loc[yr, "est"], 1), ours_lo=round(100 * qiowa.loc[yr, "lo"], 1),
                     ours_hi=round(100 * qiowa.loc[yr, "hi"], 1), source=SRC[f"brief{str(yr)[2:]}"]))
bench = pd.DataFrame(rows); bench["diff_pp"] = (bench.ours - bench.published).round(1)
save(bench, "tableA5_published_benchmarks")
print(f"{(bench.diff_pp.abs() <= 0.1).sum()} of {len(bench)} published values reproduced to within 0.1 point; "
      f"exact: {(bench.diff_pp == 0).sum()}")
bench[bench.diff_pp.abs() > 0.05]

# %% [markdown]
# Every subgroup value in both briefs is reproduced (one differs by 0.1 point, a rounding difference). Two values
# differ:
#
# * **2023 quit attempts, 46.8% here vs 47.2% published.** The brief's figure, and its count of 142,072 smokers who
#   tried to quit, are reproduced exactly with the final weight `_LLCPWT` on the version 1–2 sample (next cell). This
#   analysis uses the combined questionnaire-version weights, the CDC method for an item carried on more than one
#   version; the choice moves the 2023 estimate by 0.4 points and changes no conclusion (Table 11 already reports it).
# * **2011 smoking, 20.4% here vs 20.1% in a 2018 state tobacco brief.** Neither the landline weight nor `_RFSMOK3`
#   reproduces 20.1%; the same brief's 2018 value (16.6%) matches exactly. The small difference is unexplained and
#   does not affect any comparison in this analysis.

# %%
y23 = df[(df.year == 2023) & df.QSTVER.isin([11, 21, 12, 22])].copy(); y23["w"] = y23["_LLCPWT"]
r = bp.domain_mean(y23, "quit_attempt")
print(f"2023 quit attempts with _LLCPWT on versions 1-2: {100 * r['est']:.2f}% ; weighted count who tried to quit: "
      f"{(y23.w * y23.quit_attempt.eq(1)).sum():,.0f}  (brief: 47.2%, 142,072)")

# %% [markdown]
# ### 12b. NCI model-based county estimates (2021–2023)
#
# The NCI *Small Area Estimates for Cancer-Related Measures* (sae.cancer.gov; the same estimates are served by State
# Cancer Profiles) combine BRFSS with the National Health Interview Survey (NHIS) and county covariates. The model
# adjusts BRFSS for telephone noncoverage and nonresponse using NHIS, and borrows strength across counties, so for
# counties with little sample the estimate leans on the model. Two consequences for this comparison:
#
# 1. **Level.** NHIS (a household interview) has historically measured lower adult smoking than BRFSS, so NCI values
#    are expected to sit somewhat below direct BRFSS estimates.
# 2. **Spread.** Small-county NCI values are pulled toward model predictions, so they vary less than direct
#    estimates.
#
# What *should* agree is the ordering of counties with a reasonable sample, and the direction of differences
# between groups. The check therefore pools 2021–2023 (the NCI period) and compares, for every county with a
# text-assigned sample, the direct estimate with NCI's value, for both sexes, men and women.
#
# The reference file holds NCI's 2021–2023 county estimates (99 counties × 3 sex groups). NCI also posts 2011–2013,
# 2014–2016 and 2017–2019 on sae.cancer.gov, but that site draws its tables with JavaScript and they could not be
# retrieved for this analysis. **To add them**, export the Iowa county table for a period from the site, and append
# rows to the CSV with `period` written as e.g. `2014-2016` and the same columns; the cells below loop over every
# period in the file.

# %%
nci = pd.read_csv(HERE / bp.NCI_REFERENCE)
print(nci.groupby(["period", "sex"]).size().rename("counties").to_frame().T)
direct = []
for per in sorted(nci.period.unique()):
    y0, y1 = map(int, per.split("-")); yrs = list(range(y0, y1 + 1))
    if not set(yrs) <= set(df.year.unique()):
        print("skipping", per, "(years not in the BRFSS files)"); continue
    direct.append(bp.county_direct(df, yrs).assign(period=per))
direct = pd.concat(direct, ignore_index=True)
cmp_ = nci.merge(direct.drop(columns="county"), on=["period", "sex", "fips"], how="left")
cmp_["diff_pp"] = cmp_.direct - cmp_.nci_pct
cmp_["nci_in_direct_ci"] = cmp_.nci_pct.between(cmp_.lo, cmp_.hi)
cmp_["cis_overlap"] = (cmp_.lo <= cmp_.nci_ucl) & (cmp_.hi >= cmp_.nci_lcl)
save(cmp_, "table12_nci_county_comparison")

def summarise(g, min_n=100):
    b = g[g.n >= min_n]
    w = g.wpop.fillna(0)
    return pd.Series(dict(counties=len(g), counties_n100=len(b), r_n100=b[["direct", "nci_pct"]].corr().iloc[0, 1],
                          spearman_n100=b[["direct", "nci_pct"]].corr(method="spearman").iloc[0, 1],
                          mean_diff_n100=b.diff_pp.mean(), median_diff_n100=b.diff_pp.median(),
                          popweighted_diff_all=np.average(g.diff_pp.fillna(0), weights=w),
                          sd_direct_n100=b.direct.std(), sd_nci_n100=b.nci_pct.std(),
                          pct_nci_inside_direct_ci_n100=100 * b.nci_in_direct_ci.mean(), pct_ci_overlap_n100=100 * b.cis_overlap.mean()))
nci_summary = save(cmp_.groupby(["period", "sex"]).apply(summarise, include_groups=False).reset_index(), "table12b_nci_agreement_summary")
nci_summary.round(2)

# %% [markdown]
# Direct and NCI county values agree closely for both sexes combined: high correlation among counties with at least
# 100 respondents, direct estimates about 2 points higher on average (the expected NHIS adjustment), and NCI's
# value inside the direct 95% CI for most counties. Agreement is weaker for the sex-specific estimates (below).

# %%
KEY = {"Polk": "Polk County", **{c: "Nearby counties" for c in ["Boone", "Dallas", "Jasper", "Madison", "Marion", "Story", "Warren"]},
       **{c: "Other metro counties" for c in ["Black Hawk", "Dubuque", "Johnson", "Linn", "Pottawattamie", "Scott", "Woodbury"]}}
key = cmp_[cmp_.county.isin(KEY) & (cmp_.period == "2021-2023")].copy()
key["group"] = key.county.map(KEY)
key["cell_direct"] = key.direct.round(1).astype(str) + " (" + key.lo.round(1).astype(str) + "–" + key.hi.round(1).astype(str) + ")"
key["cell_nci"] = key.nci_pct.round(1).astype(str) + " (" + key.nci_lcl.round(1).astype(str) + "–" + key.nci_ucl.round(1).astype(str) + ")"
key_wide = key.pivot_table(index=["group", "county"], columns="sex", values=["n", "cell_direct", "cell_nci", "diff_pp"], aggfunc="first")
save(key[["period", "group", "county", "sex", "n", "direct", "lo", "hi", "nci_pct", "nci_lcl", "nci_ucl", "diff_pp", "nci_in_direct_ci"]],
     "table12c_nci_key_counties")
key_wide.reindex(columns=["Both", "Male", "Female"], level=1)

# %% [markdown]
# **Group and state level.** NCI does not post a combined value for the analysis groups, so each group's NCI value is
# the average of its counties weighted by their BRFSS adult population (weighted respondent counts; an approximation
# for ranking purposes). The direct value is the group's domain estimate. Polk is also shown with the county raking
# group (`_LLCPM13`) as the county definition.

# %%
rows = []
p21 = bp.pooled(df, bp.NCI_YEARS)
for sex in ["Both", "Male", "Female"]:
    sm = np.ones(len(p21), bool) if sex == "Both" else bp.mask(p21, "sex", sex)
    c = cmp_[(cmp_.sex == sex) & (cmp_.period == "2021-2023")]
    for g, fips in [("Polk County", bp.POLK), ("Nearby counties", bp.NEARBY), ("Other metro counties", bp.OTHER_METRO),
                    ("Iowa overall", None)]:
        cc = c if fips is None else c[c.fips.isin([19000 + f for f in fips])]
        nci_g = np.average(cc.nci_pct, weights=cc.wpop.fillna(0))
        r = bp.domain_mean(p21, "current_smoker", sm & GEO_F[g](p21)); lo, hi = bp.logit_ci(r["est"], r["se"])
        rows.append(dict(sex=sex, geo=g, n=r["n"], direct=100 * r["est"], lo=100 * float(lo), hi=100 * float(hi), nci_popweighted=nci_g))
    r = bp.domain_mean(p21, "current_smoker", sm & p21.polk_ref.eq(1).to_numpy()); lo, hi = bp.logit_ci(r["est"], r["se"])
    pk = c[c.fips == 19153].iloc[0]
    rows.append(dict(sex=sex, geo="Polk County (raking-group definition)", n=r["n"], direct=100 * r["est"], lo=100 * float(lo),
                     hi=100 * float(hi), nci_popweighted=pk.nci_pct))
nci_groups = pd.DataFrame(rows); nci_groups["diff_pp"] = nci_groups.direct - nci_groups.nci_popweighted
save(nci_groups, "table12d_nci_group_comparison")
nci_groups.pivot_table(index="geo", columns="sex", values=["direct", "nci_popweighted", "diff_pp"], sort=False).round(1)

# %% [markdown]
# ### 12c. Coherence of NCI's sex-specific estimates
#
# NCI fits the male, female and both-sexes estimates separately. A coherent set has the both-sexes value between the
# male and female values. The cell below counts the counties where it is not, and compares the direction of the
# male–female difference with the direct estimates.

# %%
w = nci[nci.period == "2021-2023"].pivot_table(index="county", columns="sex", values="nci_pct")
w["both_outside_sex_range"] = (w.Both > w[["Male", "Female"]].max(axis=1)) | (w.Both < w[["Male", "Female"]].min(axis=1))
w["implied_female_share"] = (w.Both - w.Male) / (w.Female - w.Male)
dsex = cmp_[cmp_.period == "2021-2023"].pivot_table(index="county", columns="sex", values=["direct", "n"])
w["direct_male_minus_female"] = dsex["direct"]["Male"] - dsex["direct"]["Female"]
w["nci_male_minus_female"] = w.Male - w.Female
w["n_both"] = dsex["n"]["Both"]
save(w.reset_index(), "table12e_nci_sex_coherence")
big = w[w.n_both >= 500]
print(f"NCI both-sexes value outside its own male-female range: {int(w.both_outside_sex_range.sum())} of {len(w)} counties")
print(f"NCI female > male: {int((w.Female > w.Male).sum())} counties | direct female > male (counties with n >= 500): "
      f"{int((big.direct_male_minus_female < 0).sum())} of {len(big)}")
w.loc[["Polk", "Warren", "Dallas", "Linn", "Black Hawk", "Woodbury", "Scott"]].round(2)

# %% [markdown]
# For Polk, NCI's sex-specific values (women 14.1%, men 10.5%) reverse the direct BRFSS pattern (men 16.5%, women
# 10.9%, about 1,400 respondents of each sex) and NCI's own statewide pattern (men higher in most counties). NCI's
# Polk male value lies well outside the direct 95% CI. Warren County's female value (18.9%, CI 17.0–20.9) is far above
# its both-sexes value (9.7%), with a CI narrower than Polk's despite a fraction of the sample. These look like
# problems in the posted sex-specific county estimates rather than in the BRFSS files. **The NCI sex-specific county
# values are therefore not used as a benchmark for Polk**; the both-sexes values are.

# %%
fig, axes = plt.subplots(1, 3, figsize=(13, 4.4), sharex=True, sharey=True)
for ax, sex in zip(axes, ["Both", "Male", "Female"]):
    c = cmp_[(cmp_.sex == sex) & (cmp_.period == "2021-2023") & (cmp_.n >= 30)]
    ax.plot([0, 35], [0, 35], color="#c2c2c2", lw=1, ls="--")
    ax.scatter(c.nci_pct, c.direct, s=np.clip(c.n / 8, 6, 250), color=GREY, alpha=0.45, lw=0)
    for nm in ["Polk", "Warren", "Dallas"]:
        r = c[c.county == nm]
        if len(r):
            ax.scatter(r.nci_pct, r.direct, s=np.clip(r.n / 8, 6, 250), color=POLK_BLUE if nm == "Polk" else INK, lw=0)
            ax.annotate(nm, (r.nci_pct.item(), r.direct.item()), xytext=(5, -3), textcoords="offset points", fontsize=8.5)
    ax.set_title({"Both": "Both sexes", "Male": "Men", "Female": "Women"}[sex], loc="left")
    ax.set_xlabel("NCI model-based estimate (%)"); ax.set_xlim(0, 35); ax.set_ylim(0, 35)
axes[0].set_ylabel("Direct BRFSS estimate (%)")
fig.suptitle("Figure 7. County smoking 2021–2023: direct BRFSS vs NCI small-area estimates (dashed line = equal)",
             x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, -0.02, "Counties with at least 30 respondents; marker area proportional to sample size. "
         "Source: Iowa BRFSS (text-assigned county); NCI State Cancer Profiles, 2021–2023.", fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(OUT / "figures" / "fig7_nci_vs_direct.png", bbox_inches="tight"); plt.show()

# %% [markdown]
# ## 13. Sex-specific trends
#
# Men and women separately, for Polk and its comparators: annual smoking (2011–2025), five-year period estimates
# for smoking, quit attempts and the quit ratio, linear trends, and the male–female gap in Polk. Sex is `SEX`
# (2011–2017), `SEX1` (2018) and `_SEX` (2019–2025); 33 respondents across 2016–2018 have no usable value. Polk has
# about 400–650 respondents of each sex per year, enough for annual smoking estimates by sex but not for annual
# quit-attempt estimates (only 20–90 smokers of each sex per year), so quit attempts by sex use five-year periods.

# %%
SEXES = ["Male", "Female"]
GEO4 = ["Polk County", "Nearby counties", "Other metro counties", "Iowa overall"]
rows = []
for yr in ALL:
    d = df[df.year == yr]
    for g in GEO4:
        for sex in SEXES:
            m = GEO_F[g](d) & bp.mask(d, "sex", sex)
            r = bp.domain_mean(d, "current_smoker", m); lo, hi = bp.logit_ci(r["est"], r["se"])
            rows.append(dict(year=yr, geo=g, sex=sex, n=r["n"], neff=r["neff"], est=r["est"], se=r["se"], lo=float(lo), hi=float(hi),
                             flag=bp.flag(r["n"], r["se"], r["est"], neff=r["neff"])))
smk_sex = save(pd.DataFrame(rows), "table13_smoking_annual_by_sex")
print("Table 13. Current smoking by sex, weighted % (* = less reliable)")
smk_sex.assign(cell=smk_sex.est.map(pct) + np.where(smk_sex.flag, "*", "")).pivot_table(
    index="year", columns=["geo", "sex"], values="cell", aggfunc="first")[[(g, s) for g in GEO4 for s in SEXES]]

# %%
MALE_C, FEMALE_C = "#0b5cad", "#d1576b"
fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.4), sharey=True)
for ax, comp in zip(axes, ["Iowa overall", "Nearby counties"]):
    for sex, col in [("Male", MALE_C), ("Female", FEMALE_C)]:
        p = smk_sex[(smk_sex.geo == "Polk County") & (smk_sex.sex == sex)]
        q = smk_sex[(smk_sex.geo == comp) & (smk_sex.sex == sex)]
        ax.fill_between(p.year, 100 * p.lo, 100 * p.hi, color=col, alpha=0.12, lw=0)
        ax.plot(p.year, 100 * p.est, color=col, lw=2.2, marker="o", ms=4, label=f"Polk, {sex.lower()}")
        ax.plot(q.year, 100 * q.est, color=col, lw=1.4, ls="--", label=f"{comp}, {sex.lower()}")
    ax.set_title(f"Polk vs {comp.lower() if comp != 'Iowa overall' else 'Iowa overall'}", loc="left")
    ax.set_xticks(range(2011, 2026, 2)); ax.set_ylim(0, 30); ax.legend(fontsize=8.5, loc="lower left", ncol=2)
axes[0].set_ylabel("Current smokers (% of adults)")
def polk_pair_sex(sex, yrs):
    return bp.period_estimate(df, "current_smoker", lambda x: polk(x) & bp.mask(x, "sex", sex), yrs)["est"]
pm0, pm1 = polk_pair_sex("Male", [2011, 2012, 2013]), polk_pair_sex("Male", [2023, 2024, 2025])
pf0, pf1 = polk_pair_sex("Female", [2011, 2012, 2013]), polk_pair_sex("Female", [2023, 2024, 2025])
fig.suptitle(f"Figure 8. Smoking by sex: Polk men {pct(pm0)}% → {pct(pm1)}%, women {pct(pf0)}% → {pct(pf1)}% (2011–13 → 2023–25)",
             x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, -0.02, "Solid = Polk County with 95% CI; dashed = comparator. Source: Iowa BRFSS, weighted.", fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(OUT / "figures" / "fig8_smoking_by_sex.png", bbox_inches="tight"); plt.show()

# %% [markdown]
# **Period estimates, change and trend by sex.** Start = 2011–2013, end = 2023–2025 (as in Table 5); slope from
# `y ~ year` over 2011–2025. Quit attempts are compared within periods because of the 2021 instrument change; the
# segmented model by sex is shown for Iowa overall, where the sample allows it.

# %%
rows = []
for oname, frame, y in [("Current smoking", df, "current_smoker"), ("Quit attempt", dq, "quit_attempt"), ("Quit ratio", df, "former_among_ever")]:
    for g in GEO4:
        for sex in SEXES:
            f = (lambda x, g=g, sex=sex: GEO_F[g](x) & bp.mask(x, "sex", sex))
            for plab, pyrs in PERIODS.items():
                r = bp.period_estimate(frame, y, f, pyrs); lo, hi = bp.logit_ci(r["est"], r["se"])
                rows.append(dict(outcome=oname, geo=g, sex=sex, period=plab, est_pct=100 * r["est"], lo=100 * float(lo),
                                 hi=100 * float(hi), n=r["n"], neff=r["neff"], flag=bp.flag(r["n"], r["se"], r["est"], neff=r["neff"])))
sex_periods = save(pd.DataFrame(rows), "table13b_period_estimates_by_sex")
sex_periods.assign(cell=sex_periods.est_pct.round(1).astype(str) + np.where(sex_periods.flag, "*", "")).pivot_table(
    index=["outcome", "geo", "sex"], columns="period", values="cell", aggfunc="first", sort=False)

# %%
rows = []
for oname, frame, y in [("Current smoking", df, "current_smoker"), ("Quit ratio", df, "former_among_ever")]:
    for g in GEO4:
        for sex in SEXES:
            f = (lambda x, g=g, sex=sex: GEO_F[g](x) & bp.mask(x, "sex", sex))
            s = bp.trend_slope(frame, y, f, ALL); c = bp.change_between(frame, y, f, [2011, 2012, 2013], [2023, 2024, 2025])
            rows.append(dict(outcome=oname, geo=g, sex=sex, start_pct=100 * c["est1"], end_pct=100 * c["est2"],
                             change_pp=100 * c["diff"], change_lo=100 * c["lo"], change_hi=100 * c["hi"], rel_change_pct=100 * c["rel_change"],
                             slope_pp_per_yr=s["slope_pp"], slope_lo=s["lo_pp"], slope_hi=s["hi_pp"], n_start=c["n1"], n_end=c["n2"]))
sex_trends = save(pd.DataFrame(rows), "table13c_trends_by_sex")
sex_trends.round(2)

# %%
rows = []
for g in GEO4:
    for sex in SEXES:
        f = (lambda x, g=g, sex=sex: GEO_F[g](x) & bp.mask(x, "sex", sex))
        seg = bp.segmented_trend(dq, "quit_attempt", f)
        rows.append(dict(geo=g, sex=sex, pre2021_slope_pp=100 * seg.loc["year_c", "coef"], pre_lo=100 * seg.loc["year_c", "lo"],
                         pre_hi=100 * seg.loc["year_c", "hi"], shift_2021_pp=100 * seg.loc["post", "coef"],
                         shift_lo=100 * seg.loc["post", "lo"], shift_hi=100 * seg.loc["post", "hi"],
                         post2021_slope_pp=100 * seg.loc["post_slope", "coef"]))
sex_seg = save(pd.DataFrame(rows), "table13d_quit_attempt_segmented_by_sex")
sex_seg.round(2)

# %% [markdown]
# **The male–female gap in Polk.** Absolute gap (men minus women) and ratio by period, with the change between
# 2011–2015 and 2021–2025; the same contrast for the comparators.

# %%
rows = []
for frame, y, ylab in [(df, "current_smoker", "Current smoking"), (dq, "quit_attempt", "Quit attempt"), (df, "former_among_ever", "Quit ratio")]:
    for g in GEO4:
        for plab, pyrs in PERIODS.items():
            gg = bp.gap(frame, y, "sex", "Male", "Female", GEO_F[g], pyrs)
            rows.append(dict(outcome=ylab, geo=g, period=plab, male_pct=100 * gg["est_a"], female_pct=100 * gg["est_b"],
                             gap_pp=100 * gg["diff"], gap_lo=100 * gg["lo"], gap_hi=100 * gg["hi"], ratio=gg["ratio"],
                             n_male=gg["n_a"], n_female=gg["n_b"]))
sex_gaps = save(pd.DataFrame(rows), "table13e_sex_gap")
sex_gaps.pivot_table(index=["outcome", "geo"], columns="period", values="gap_pp", sort=False).round(1)

# %%
g13 = sex_gaps[sex_gaps.outcome == "Current smoking"]
fig, ax = plt.subplots(figsize=(8.5, 3.8))
xs = np.arange(len(PERIODS)); wbar = 0.2
for i, (g, col) in enumerate(zip(GEO4, [POLK_BLUE, "#9dc8f7", "#c2c2c2", INK2])):
    t = g13[g13.geo == g]
    ax.bar(xs + (i - 1.5) * wbar, t.gap_pp, wbar, color=col, label=g)
    ax.errorbar(xs + (i - 1.5) * wbar, t.gap_pp, yerr=[t.gap_pp - t.gap_lo, t.gap_hi - t.gap_pp], fmt="none", ecolor=INK, lw=0.8, capsize=2)
ax.axhline(0, color=INK, lw=0.8); ax.set_xticks(xs); ax.set_xticklabels(PERIODS.keys()); ax.grid(axis="x", visible=False)
ax.set_ylabel("Men minus women (percentage points)"); ax.legend(fontsize=8.5, ncol=2, loc="upper right")
fig.suptitle("Figure 9. The male–female smoking gap by period", x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.01, -0.03, "Bars = absolute gap with 95% CI; pooled 5-year periods. Source: Iowa BRFSS, weighted.", fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(OUT / "figures" / "fig9_sex_gap.png", bbox_inches="tight"); plt.show()

# %% [markdown]
# ## 14. Sample size needed to stratify Polk results by sex within income, education and race/ethnicity
#
# This section does **not** estimate smoking for sex × income, sex × education or sex × race/ethnicity cells. It
# reports how many Polk respondents (and smokers) fall in each cell, and how many would be needed for estimates of
# useful precision.
#
# **Inputs (Polk, 2021–2025).** Unweighted respondents and current smokers per cell, per average year; the Kish design
# effect from unequal weights within the cell (`deff = 1 + CV²` of the weights; clustering is ignored because Polk
# PSUs are single households). Planning prevalence for a cell is the published-style *marginal* value for the
# level in Polk 2021–2025 (both sexes, Table 6); the planning quit-attempt rate is Polk's 2021–2025 value.
#
# **Targets.** For smoking (all adults): (a) reportable under this analysis's rule (n ≥ 50, effective n ≥ 50, RSE ≤
# 30%); (b) 95% CI of ±5 points; (c) 80% power (two-sided α = 0.05) to detect a male–female *ratio* of 1.5 within the
# level (for example 24% vs 16%; Polk's overall ratio in 2021–2025 is 1.34); (d) 80% power to detect a 5-point
# absolute difference. For quit attempts (current smokers): (e) ±10 points; (f) 80% power for a 10-point difference. Required effective n is converted to actual respondents with the cell's design
# effect, then to **years of Polk data** at the current annual cell size, and to the **annual Polk sample** that would
# reach the target with a five-year pool, if the cell's share of the sample stays the same.

# %%
from math import ceil
DIMS = {"income": [l for l in LEVEL_ORDER["income"] if l != "Not reported"],
        "education": LEVEL_ORDER["education"], "race_eth": LEVEL_ORDER["race_eth"]}
RECENT = PERIODS["2021–2025"]; NY = len(RECENT)
pr = df[df.year.isin(RECENT) & (df.geo == "Polk County")]
pq = dq[dq.year.isin(RECENT) & (dq.geo == "Polk County") & dq.quit_attempt.notna()]
polk_n_year = len(pr[pr.current_smoker.notna()]) / NY
p_quit = periods[(periods.outcome == "Quit attempt") & (periods.period == "2021–2025") & (periods.geo == "Polk County")].est_pct.item() / 100
TARGETS = {  # name: (outcome, effective-n function of planning p)
    "a_smk_reportable": ("smoking", lambda p: max(50.0, bp.n_for_rse(p, 0.30))),
    "b_smk_pm5": ("smoking", lambda p: bp.n_for_halfwidth(p, 0.05)),
    "c_smk_ratio1.5": ("smoking", lambda p: bp.n_two_prop(0.8 * p, 1.2 * p)),
    "d_smk_diff5": ("smoking", lambda p: bp.n_two_prop(p - 0.025, p + 0.025)),
    "e_quit_pm10": ("quit", lambda p: bp.n_for_halfwidth(p, 0.10)),
    "f_quit_diff10": ("quit", lambda p: bp.n_two_prop(p - 0.05, p + 0.05)),
}
rows = []
for var, levels in DIMS.items():
    for lev in levels:
        p_smk = sub_smk[(sub_smk.variable == var) & (sub_smk.level == lev) & (sub_smk.period == "2021–2025")].est.item()
        for sex in SEXES:
            a = pr[(pr[var] == lev) & (pr.sex == sex) & pr.current_smoker.notna()]
            s = pq[(pq[var] == lev) & (pq.sex == sex)]
            base = dict(variable=BY[var], level=lev, sex=sex, n_adults_5yr=len(a), n_adults_per_year=len(a) / NY,
                        share_of_polk_sample_pct=100 * len(a) / (polk_n_year * NY), deff_adults=bp.kish_deff(a.w),
                        n_smokers_5yr=int(a.current_smoker.eq(1).sum()), n_quit_valid_5yr=len(s), n_quit_valid_per_year=len(s) / NY,
                        deff_smokers=bp.kish_deff(s.w) if len(s) > 1 else np.nan, planning_p_smoking=p_smk, planning_p_quit=p_quit)
            for tname, (outc, fn) in TARGETS.items():
                p = p_smk if outc == "smoking" else p_quit
                deff = base["deff_adults"] if outc == "smoking" else base["deff_smokers"]
                per_year = base["n_adults_per_year"] if outc == "smoking" else base["n_quit_valid_per_year"]
                share = (len(a) / (polk_n_year * NY)) if outc == "smoking" else (len(s) / (polk_n_year * NY))
                need = max(50.0, fn(p) * deff)          # actual respondents (or smokers) needed in the cell
                have = base["n_adults_5yr"] if outc == "smoking" else base["n_quit_valid_5yr"]
                rows.append({**base, "target": tname, "outcome": outc, "need_n": need, "have_n_5yr": have,
                             "met_with_5yr_pool": have >= need,
                             "years_needed": need / per_year if per_year > 0 else np.inf,
                             "cell_n_per_year_for_5yr_pool": need / NY, "cell_n_per_year_now": per_year,
                             "polk_annual_sample_for_5yr_pool": need / (NY * share) if share > 0 else np.inf})
ss = save(pd.DataFrame(rows), "table14_sex_stratification_sample_size")
print(f"Polk respondents per year 2021–2025: {polk_n_year:,.0f}; planning quit-attempt rate: {100 * p_quit:.1f}%")
counts = ss.drop_duplicates(["variable", "level", "sex"]).pivot_table(
    index=["variable", "level"], columns="sex", values=["n_adults_per_year", "n_quit_valid_per_year", "deff_adults"], sort=False)
counts.round(1)

# %%
def yrs(x):
    return ">50" if not np.isfinite(x) or x > 50 else f"{ceil(x)}"
# The smaller of the two sex cells sets the requirement for a male–female comparison within a level.
summ = (ss.groupby(["variable", "level", "target"], sort=False)
          .agg(years_needed=("years_needed", "max"), polk_annual_sample=("polk_annual_sample_for_5yr_pool", "max"),
               cell_n_per_year_needed=("cell_n_per_year_for_5yr_pool", "max"), cell_n_per_year_now=("cell_n_per_year_now", "min"),
               met_now=("met_with_5yr_pool", "all"), min_n_5yr=("have_n_5yr", "min")).reset_index())
summ = save(summ, "table14b_sex_stratification_summary")
view = summ.assign(cell=summ.years_needed.map(yrs) + " yrs | " + summ.polk_annual_sample.map(lambda v: f"{v:,.0f}/yr" if np.isfinite(v) else "n/a"))
print("Years of Polk data needed (at current cell sizes) | annual Polk sample needed for a 5-year pool — larger of the two sexes")
view.pivot_table(index=["variable", "level"], columns="target", values="cell", aggfunc="first", sort=False)

# %%
tgt_lab = {"a_smk_reportable": "Smoking: reportable", "b_smk_pm5": "Smoking: ±5 pts",
           "c_smk_ratio1.5": "Smoking: detect 1.5× M–F ratio", "e_quit_pm10": "Quit attempts: ±10 pts"}
t = summ[summ.target.isin(tgt_lab)].copy(); t["lab"] = t.level.str.replace(", non-Hispanic", " NH")
cells_ = t.drop_duplicates(["variable", "level"])[["variable", "level", "lab"]].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(9.5, 0.36 * len(cells_) + 1.2))
for j, (tg, col, mk) in enumerate(zip(tgt_lab, ["#9dc8f7", POLK_BLUE, INK, "#d1576b"], ["o", "o", "D", "s"])):
    tt = cells_.merge(t[t.target == tg], on=["variable", "level", "lab"])
    ax.scatter(np.clip(tt.years_needed, 0.3, 70), np.arange(len(tt)) + (j - 1.5) * 0.12, color=col, marker=mk, s=38, label=tgt_lab[tg], zorder=3)
ax.axvline(5, color=GREY, ls="--", lw=1); ax.text(5.2, -0.8, "5-year pool", fontsize=8, color=INK2)
ax.set_xscale("log"); ax.set_xlim(0.3, 80); ax.set_xticks([0.5, 1, 2, 5, 10, 20, 50]); ax.set_xticklabels(["0.5", "1", "2", "5", "10", "20", "50+"])
ax.set_yticks(range(len(cells_))); ax.set_yticklabels(cells_.lab); ax.invert_yaxis(); ax.grid(axis="y", visible=False)
ax.set_xlabel("Years of Polk BRFSS data needed at current sample sizes (smaller sex cell)")
ax.legend(fontsize=8.5, loc="upper center", bbox_to_anchor=(0.45, -0.14), ncol=4)
fig.suptitle("Figure 10. Sample needed to report Polk results by sex within income, education and race",
             x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
fig.text(0.01, -0.05, "Planning values: Polk 2021–2025 marginal prevalence of each level; Kish design effect of the cell. "
         "No intersectional prevalence is estimated.", fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(OUT / "figures" / "fig10_sex_stratification_sample_size.png", bbox_inches="tight"); plt.show()

# %% [markdown]
# **Reading Table 14b.** `years_needed` is how many years of Polk data, at today's cell sizes, the smaller sex cell
# needs to reach the target; `polk_annual_sample` is the total Polk sample per year that would reach it with a
# five-year pool if the cell kept its current share; `cell_n_per_year_needed` is the number of respondents (or smokers
# answering the quit item) needed *in each sex cell* per year, the figure to plan a targeted oversample against, and
# `cell_n_per_year_now` is the current number. Quit-attempt cells need far more data than smoking cells because only
# smokers who were asked the item count, and in 2022 and 2024 only one questionnaire version carried it.

# %% [markdown]
# ## 15. Which Polk groups to target
#
# The purpose of the subgroup results is to find groups for cessation outreach, not to rank statistical
# significance. Three descriptive criteria, set in the next cell and easy to change:
#
# * **High rate**: 2021–2025 smoking at least 1.25 times Polk's overall rate;
# * **Slow or stalled decline**: relative decline from 2011–2015 to 2021–2025 less than half of Polk's overall
#   relative decline;
# * **Low quit attempts**: 2021–2025 quit attempts at least 3 points below Polk's overall rate.
#
# Each group also shows its share of Polk's smokers, which indicates reach. Estimates flagged as less reliable are
# marked; a group meeting a criterion only on an unreliable estimate is shown as "possible".

# %%
HIGH_RATE_RATIO, SLOW_DECLINE_SHARE, LOW_QUIT_PP = 1.25, 0.5, 3.0
pk = periods[(periods.geo == "Polk County")].set_index(["outcome", "period"]).est_pct
polk_ref_vals = dict(prev_recent=pk[("Current smoking", "2021–2025")], prev_early=pk[("Current smoking", "2011–2015")],
                     quit_recent=pk[("Quit attempt", "2021–2025")])
polk_ref_vals["rel_decline"] = 100 * (1 - polk_ref_vals["prev_recent"] / polk_ref_vals["prev_early"])
recent_pool = bp.pooled(df, RECENT); pm_recent = polk(recent_pool)
smokers_total = bp.domain_total(recent_pool, "current_smoker", pm_recent)["est"]
rows = []
for var in BY:
    for lev in LEVEL_ORDER[var]:
        s = sub_smk[(sub_smk.variable == var) & (sub_smk.level == lev)].set_index("period")
        q = sub_qa[(sub_qa.variable == var) & (sub_qa.level == lev)].set_index("period")
        if "2021–2025" not in s.index: continue
        f = (lambda x, var=var, lev=lev: polk(x) & bp.mask(x, var, lev))
        sl = bp.trend_slope(df, "current_smoker", f, ALL)
        tot = bp.domain_total(recent_pool, "current_smoker", pm_recent & bp.mask(recent_pool, var, lev))
        prev_r, prev_e = 100 * s.loc["2021–2025", "est"], 100 * s.loc["2011–2015", "est"]
        rows.append(dict(variable=BY[var], level=lev, prev_2011_15=prev_e, prev_2021_25=prev_r, prev_flag=bool(s.loc["2021–2025", "flag"] or s.loc["2011–2015", "flag"]),
                         change_pp=prev_r - prev_e, rel_decline_pct=100 * (1 - prev_r / prev_e), slope_pp_per_yr=sl["slope_pp"],
                         slope_lo=sl["lo_pp"], slope_hi=sl["hi_pp"],
                         quit_2016_20=100 * q.loc["2016–2020", "est"], quit_2021_25=100 * q.loc["2021–2025", "est"],
                         quit_flag=bool(q.loc["2021–2025", "flag"]), n_smokers_quit_2021_25=int(q.loc["2021–2025", "n"]),
                         smokers_per_year=tot["est"], share_of_polk_smokers_pct=100 * tot["est"] / smokers_total))
tm = pd.DataFrame(rows)
tm["high_rate"] = tm.prev_2021_25 >= HIGH_RATE_RATIO * polk_ref_vals["prev_recent"]
tm["slow_decline"] = tm.rel_decline_pct < SLOW_DECLINE_SHARE * polk_ref_vals["rel_decline"]
tm["low_quit"] = tm.quit_2021_25 <= polk_ref_vals["quit_recent"] - LOW_QUIT_PP
def status(row, crit, flagcol):
    return "" if not row[crit] else ("possible" if row[flagcol] else "yes")
for crit, fc in [("high_rate", "prev_flag"), ("slow_decline", "prev_flag"), ("low_quit", "quit_flag")]:
    tm[crit + "_status"] = tm.apply(status, axis=1, crit=crit, flagcol=fc)
tm["criteria_met"] = tm[["high_rate", "slow_decline", "low_quit"]].sum(axis=1)
tm["criteria_met_reliable"] = (tm[["high_rate_status", "slow_decline_status", "low_quit_status"]] == "yes").sum(axis=1)
tm = tm.sort_values(["criteria_met_reliable", "criteria_met", "share_of_polk_smokers_pct"], ascending=False)
save(tm, "table15_targeting_matrix")
print("Polk overall: smoking 2011–2015 {prev_early:.1f}% → 2021–2025 {prev_recent:.1f}% (relative decline {rel_decline:.0f}%); "
      "quit attempts 2021–2025 {quit_recent:.1f}%".format(**polk_ref_vals))
print(f"Thresholds: high rate ≥ {HIGH_RATE_RATIO * polk_ref_vals['prev_recent']:.1f}%; slow decline < {SLOW_DECLINE_SHARE * polk_ref_vals['rel_decline']:.0f}% "
      f"relative; low quit ≤ {polk_ref_vals['quit_recent'] - LOW_QUIT_PP:.1f}%")
tm[["variable", "level", "prev_2021_25", "rel_decline_pct", "quit_2021_25", "share_of_polk_smokers_pct", "high_rate_status",
    "slow_decline_status", "low_quit_status", "criteria_met"]].round(1)

# %%
def short_label(var, lev):
    lev = lev.replace(", non-Hispanic", " NH")
    return {"Frequent mental distress": {"14+ days": "Frequent mental distress", "0-13 days": "No frequent distress"},
            "Sex": {"Male": "Men", "Female": "Women"}}.get(var, {}).get(lev, ("Age " + lev) if var == "Age" else lev)

fig, ax = plt.subplots(figsize=(10, 6.2))
ax.axvline(polk_ref_vals["prev_recent"], color=GREY, ls="--", lw=1); ax.axhline(polk_ref_vals["rel_decline"], color=GREY, ls="--", lw=1)
ax.axvline(HIGH_RATE_RATIO * polk_ref_vals["prev_recent"], color="#d1576b", ls=":", lw=1)
ax.axhline(SLOW_DECLINE_SHARE * polk_ref_vals["rel_decline"], color="#d1576b", ls=":", lw=1)
for r in tm.itertuples():
    col = "#d1576b" if r.low_quit and not r.quit_flag else ("#f2b8c1" if r.low_quit else POLK_BLUE)
    ax.scatter(r.prev_2021_25, r.rel_decline_pct, s=12 * r.share_of_polk_smokers_pct + 10, color=col, alpha=0.75,
               edgecolor="white" if not r.prev_flag else INK, lw=0.8 if not r.prev_flag else 1.2, zorder=3)
    if r.criteria_met >= 1 or r.share_of_polk_smokers_pct >= 30:
        ax.annotate(short_label(r.variable, r.level), (r.prev_2021_25, r.rel_decline_pct), xytext=(6, 3),
                    textcoords="offset points", fontsize=8, color=INK)
ax.set_xlabel("Current smoking 2021–2025 (% of adults in group)"); ax.set_ylabel("Relative decline since 2011–2015 (%)")
ax.text(polk_ref_vals["prev_recent"] + 0.3, ax.get_ylim()[1] - 3, "Polk overall", fontsize=8, color=INK2)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color="#d1576b", ms=8, label="Low quit attempts"),
                   Line2D([], [], marker="o", ls="", color="#f2b8c1", ms=8, label="Low quit attempts (less reliable)"),
                   Line2D([], [], marker="o", ls="", color=POLK_BLUE, ms=8, label="Quit attempts not low"),
                   Line2D([], [], marker="o", ls="", mfc="white", mec=INK, ms=8, label="Prevalence less reliable")],
          fontsize=8, loc="upper right")
fig.suptitle("Figure 11. Polk groups to target: high rates (right), slow declines (bottom), low quit attempts (red)",
             x=0.01, ha="left", fontsize=12, fontweight="bold", color=INK)
fig.text(0.01, -0.02, "Marker area = share of Polk's adult smokers. Dotted lines = targeting thresholds; dashed = Polk overall. "
         "Source: Iowa BRFSS, Polk County, pooled periods.", fontsize=8, color=INK2)
fig.tight_layout(); fig.savefig(OUT / "figures" / "fig11_targeting.png", bbox_inches="tight"); plt.show()

# %% [markdown]
# The matrix is descriptive. A group's "criteria met" count is a screening aid, not a ranking of need: groups with
# low prevalence can still hold many smokers (share of Polk smokers), and groups with few respondents carry wide
# intervals. Change the three thresholds at the top of the previous cell to see how the list moves; Table 15 holds every
# input (prevalence by period, relative decline, slope with CI, quit attempts by period, smokers per year).

# %%
print(sorted(p.name for p in (OUT / "tables").glob("*.csv")))
print(sorted(p.name for p in (OUT / "figures").glob("*.png")))
