"""
brfss_v6.py
Helper functions for the Polk County, Iowa BRFSS smoking / quit-attempt analysis (2011-2025).

Contents
  1. Constants: Iowa county FIPS list, geographic groupings, US 2000 standard population
  2. Data loading (one year or all years) from the Iowa HHS public-use CSV files
  3. County standardisation: free-text county name (CPCOUNTY) -> county FIPS, validated against _REGION
  4. Variable harmonisation across 2011-2025
  5. Design-based (Taylor-linearisation) survey estimators:
       - domain_mean(): weighted proportion for a domain with linearised SE
       - age_adjusted(): direct age standardisation with linearised SE
       - svy_glm(): survey-weighted linear / logistic regression with linearised (sandwich) SEs
  6. Convenience wrappers used by the notebook

All variance estimation follows the standard BRFSS approach used by SAS PROC SURVEY*, SUDAAN and
R's survey package: strata = _STSTR, PSU = _PSU, weight = _LLCPWT, with-replacement first-stage
variance, domain (subpopulation) estimation that keeps the full design.
"""
from __future__ import annotations

import difflib
import re
from pathlib import Path

import numpy as np
import pandas as pd

YEARS = list(range(2011, 2026))
QUIT_ATTEMPT_YEARS = YEARS                      # full series (v3): state-added items continue it after 2020

# Past-year cigarette quit attempt: identical wording every year ("During the past 12 months, have you stopped
# smoking for one day or longer because you were trying to quit smoking?"), asked of current smokers.
# 2011-2020 core STOPSMK2; from 2021 a state-added item whose variable name changes by year.
QUIT_SOURCE = {**{y: "STOPSMK2" for y in range(2011, 2021)}, 2021: "SATQ21", 2022: "SACUQ2", 2023: "SACUQ2",
               2024: "SACUQ2", 2025: "SATQ1"}
# Questionnaire versions (QSTVER) on which the item was asked. None = every respondent.
# 2022: Form A (version 1) -> _LCPWTV1. 2024: Form B (version 2) -> _LCPWTV2.
# 2023: versions 1 and 2 but NOT the single-version cell questionnaire (QSTVER 20) -> combined version weights.
QUIT_VERSIONS = {2022: {1: [11, 21]}, 2023: {1: [11, 21], 2: [12, 22]}, 2024: {2: [12, 22]}}
INSTRUMENT_BREAK = 2021      # first year the item sits in a state-added section (later in the interview)

# ---------------------------------------------------------------------------------------------
# 1. Constants
# ---------------------------------------------------------------------------------------------
IOWA_COUNTIES = {
    1: "Adair", 3: "Adams", 5: "Allamakee", 7: "Appanoose", 9: "Audubon", 11: "Benton", 13: "Black Hawk",
    15: "Boone", 17: "Bremer", 19: "Buchanan", 21: "Buena Vista", 23: "Butler", 25: "Calhoun", 27: "Carroll",
    29: "Cass", 31: "Cedar", 33: "Cerro Gordo", 35: "Cherokee", 37: "Chickasaw", 39: "Clarke", 41: "Clay",
    43: "Clayton", 45: "Clinton", 47: "Crawford", 49: "Dallas", 51: "Davis", 53: "Decatur", 55: "Delaware",
    57: "Des Moines", 59: "Dickinson", 61: "Dubuque", 63: "Emmet", 65: "Fayette", 67: "Floyd", 69: "Franklin",
    71: "Fremont", 73: "Greene", 75: "Grundy", 77: "Guthrie", 79: "Hamilton", 81: "Hancock", 83: "Hardin",
    85: "Harrison", 87: "Henry", 89: "Howard", 91: "Humboldt", 93: "Ida", 95: "Iowa", 97: "Jackson",
    99: "Jasper", 101: "Jefferson", 103: "Johnson", 105: "Jones", 107: "Keokuk", 109: "Kossuth", 111: "Lee",
    113: "Linn", 115: "Louisa", 117: "Lucas", 119: "Lyon", 121: "Madison", 123: "Mahaska", 125: "Marion",
    127: "Marshall", 129: "Mills", 131: "Mitchell", 133: "Monona", 135: "Monroe", 137: "Montgomery",
    139: "Muscatine", 141: "O'Brien", 143: "Osceola", 145: "Page", 147: "Palo Alto", 149: "Plymouth",
    151: "Pocahontas", 153: "Polk", 155: "Pottawattamie", 157: "Poweshiek", 159: "Ringgold", 161: "Sac",
    163: "Scott", 165: "Shelby", 167: "Sioux", 169: "Story", 171: "Tama", 173: "Taylor", 175: "Union",
    177: "Van Buren", 179: "Wapello", 181: "Warren", 183: "Washington", 185: "Wayne", 187: "Webster",
    189: "Winnebago", 191: "Winneshiek", 193: "Woodbury", 195: "Worth", 197: "Wright",
}
assert len(IOWA_COUNTIES) == 99

# Geographic comparison groups (edit here to change definitions; the notebook reads these)
POLK = [153]
NEARBY = [15, 49, 99, 121, 125, 169, 181]          # Boone, Dallas, Jasper, Madison, Marion, Story, Warren
OTHER_METRO = [13, 61, 103, 113, 155, 163, 193]     # Black Hawk, Dubuque, Johnson, Linn, Pottawattamie, Scott, Woodbury
# Narrower lists exactly as written in the original request (used as a sensitivity analysis)
NEARBY_NARROW = [49, 181, 169, 121, 99, 15]         # Dallas, Warren, Story, Madison, Jasper, Boone
OTHER_METRO_NARROW = [113, 103, 163, 13]            # Linn, Johnson, Scott, Black Hawk

GEO_ORDER = ["Polk County", "Nearby counties", "Other metro counties", "Iowa overall"]

# 2000 US standard population, adults 18+, six age groups (_AGE_G 1..6) -- NCHS/CDC weights
STD_POP_2000 = {1: 0.128810, 2: 0.182648, 3: 0.219077, 4: 0.181650, 5: 0.117541, 6: 0.170274}

# Columns read from each yearly file (only those present are kept)
KEEP_COLS = [
    "_STATE", "_STSTR", "_PSU", "_LLCPWT", "_REGION", "CPCOUNTY", "SEQNO",
    "_SMOKER3", "_RFSMOK3", "STOPSMK2", "SMOKE100", "SMOKDAY2",
    "_AGE_G", "_EDUCAG", "INCOME2", "INCOME3", "_RACEGR2", "_RACEGR3", "_RACEGR4",
    "SEX", "SEX1", "_SEX", "MENTHLTH", "MENTCIGS",
    "QSTVER", "DISPCODE", "_LCPWTV1", "_LCPWTV2", "_LLCPM13", "SATQ21", "SACUQ2", "SATQ1",
    "_AGEG5YR",   # v5: published state briefs report 65-74 and 75+ separately
]


# ---------------------------------------------------------------------------------------------
# 2. Loading
# ---------------------------------------------------------------------------------------------
def load_year(data_dir: str | Path, year: int) -> pd.DataFrame:
    """Read one year's Iowa public-use CSV (iadataYY_main.csv). Files contain some latin-1 bytes."""
    f = Path(data_dir) / f"iadata{year % 100:02d}_main.csv"
    df = pd.read_csv(f, usecols=lambda c: c in KEEP_COLS, encoding="latin-1",
                     dtype={"CPCOUNTY": str}, low_memory=False)
    df.insert(0, "year", year)
    return df


def load_all(data_dir: str | Path, years=YEARS) -> pd.DataFrame:
    return pd.concat([load_year(data_dir, y) for y in years], ignore_index=True)


# ---------------------------------------------------------------------------------------------
# 3. County standardisation
# ---------------------------------------------------------------------------------------------
def _norm(s: str) -> str:
    s = str(s).lower().replace("&", "and")
    s = re.sub(r"[^a-z0-9]", "", s)
    s = re.sub(r"(county|cnty|cty|co)$", "", s) if len(s) > 5 else s
    return s


COUNTY_KEYS = {_norm(v): k for k, v in IOWA_COUNTIES.items()}

# Tokens meaning refused / don't know / missing
MISSING_TOKENS = {"", "r", "d", "dk", "refused", "refuse", "ref", "dontknow", "donknow", "dontknoe", "notsure",
                  "unknown", "unk", "none", "na", "nan", "idk", "dontk", "dontkno", "dknow", "x", "xx", "n", "no",
                  "iowa_unknown"}

# Common misspellings, abbreviations and Iowa cities -> candidate county FIPS (in priority order).
# Ambiguous tokens list several candidates; the respondent's _REGION decides (see assign_county()).
ALIASES = {
    # abbreviations / phonetic spellings
    "pott": [155], "pot": [155], "potta": [155], "pottcounty": [155], "pottawattamiecounty": [155],
    "lin": [113], "lynn": [113], "lion": [119], "sue": [167], "sack": [161], "mill": [129],
    "bh": [13], "blackhawk": [13], "cg": [33], "obrian": [141], "obrien": [141], "vanburen": [177],
    "buenavista": [21], "paloalto": [147], "cerrogordo": [33], "desmoines": [57, 153],
    "dsm": [153, 57], "clark": [39], "green": [73],
    # cities (county seat or largest city) -> county
    "westdesmoines": [153, 49], "wdm": [153, 49], "ankeny": [153], "urbandale": [153, 49], "johnston": [153, 103],
    "altoona": [153], "clive": [153, 49], "pleasanthill": [153], "grimes": [153, 49], "bondurant": [153],
    "windsorheights": [153], "polkcity": [153], "mitchellville": [153], "runnells": [153],
    "waukee": [49], "adel": [49], "perry": [49], "vanmeter": [49], "dallascenter": [49],
    "indianola": [181], "norwalk": [181], "carlisle": [181, 153],
    "newton": [99], "colfax": [99], "ames": [169], "nevada": [169], "huxley": [169], "story city": [169],
    "storycity": [169], "winterset": [121], "earlham": [121], "knoxville": [125], "pella": [125],
    "cedarrapids": [113], "hiawatha": [113], "marion": [125, 113], "iowacity": [103], "coralville": [103],
    "northliberty": [103], "davenport": [163], "bettendorf": [163], "eldridge": [163], "waterloo": [13],
    "cedarfalls": [13], "siouxcity": [193], "councilbluffs": [155], "burlington": [57], "ottumwa": [179],
    "ottoman": [179], "fortdodge": [187], "ftdodge": [187], "masoncity": [33], "marshalltown": [127],
    "spencer": [41], "stormlake": [21], "lemars": [149], "keokuk": [111, 107], "fortmadison": [111],
    "oskaloosa": [123], "decorah": [191], "creston": [175], "atlantic": [29], "denison": [47],
    "independence": [19], "waverly": [17], "charlescity": [67], "grinnell": [157], "mountpleasant": [87],
    "mtpleasant": [87], "fairfield": [101], "webstercity": [79], "algona": [109], "estherville": [63],
    "orangecity": [167], "sheldon": [141, 167], "redoak": [137], "shenandoah": [145], "clarinda": [145],
    "chariton": [117], "centerville": [7], "osceola": [143, 39], "boone": [15], "jefferson": [101, 73],
    "washington": [183], "clinton": [45], "muscatine": [139], "dubuque": [61], "maquoketa": [97],
    "anamosa": [105], "vinton": [11], "tipton": [31], "toledo": [171], "tama": [171], "harlan": [165],
    "glenwood": [129], "sidney": [71], "missourivalley": [85], "logan": [85], "onawa": [133],
    "rockrapids": [119], "sibley": [143], "spiritlake": [59], "okoboji": [59], "emmetsburg": [147],
    "pocahontas": [151], "rockwell city": [25], "rockwellcity": [25], "sacity": [161], "carroll": [27],
    "jefferson city": [101], "guthriecenter": [77], "audubon": [9], "greenfield": [1], "corning": [3],
    "bedford": [173], "mountayr": [159], "leon": [53], "corydon": [185], "albia": [135], "bloomfield": [51],
    "keosauqua": [177], "wapellocity": [115], "wapello": [179], "sigourney": [107], "montezuma": [157],
    "eldora": [83], "iowafalls": [83], "hampton": [69], "allison": [23], "grundycenter": [75],
    "waukon": [5], "elkader": [43], "westunion": [65], "oelwein": [65], "newhampton": [37], "cresco": [89],
    "osage": [131], "northwood": [195], "forestcity": [189], "garner": [81], "britt": [81], "clarion": [197],
    "eaglegrove": [197], "dakotacity": [91], "humboldt": [91], "ida grove": [93], "idagrove": [93],
    "cherokee": [35], "manchester": [55], "delhi": [55], "marengo": [95], "williamsburg": [95],
    "wellman": [183], "kalona": [183], "columbusjunction": [115], "lamoni": [53], "osceolacity": [39],
    "westliberty": [139], "siouxcenter": [167], "desmoinescity": [153], "cityofdesmoines": [153],
    "muskateen": [139], "buena": [21], "bv": [21], "cerro": [33], "lyn": [113], "craw": [47],
    "kiakuk": [111, 107], "keokuck": [111, 107], "john": [103], "wood": [193],
}
# Tokens that are not county names (Spanish "don't know", numeric DK/refused codes, the state name)
MISSING_TOKENS |= {"nosabe", "nose", "777", "999", "888", "77", "99", "88888", "7777", "9999"}


def build_region_lookup(df: pd.DataFrame) -> pd.DataFrame:
    """Modal _REGION for each county and year, estimated from exact (normalised) county-name matches.
    _REGION is derived by the state from the (hidden) county code, so it is an independent check."""
    k = df["CPCOUNTY"].map(_norm)
    exact = k.map(COUNTY_KEYS)
    tmp = pd.DataFrame({"year": df["year"], "fips": exact, "region": df["_REGION"]}).dropna()
    mode = (tmp.groupby(["year", "fips"])["region"]
               .agg(lambda s: s.value_counts().idxmax()).rename("modal_region").reset_index())
    mode["fips"] = mode["fips"].astype(int)
    return mode


def _candidates(token: str) -> tuple[list[int], str]:
    """Return candidate county FIPS codes for a normalised token and the matching method."""
    if token in MISSING_TOKENS:
        return [], "missing"
    if token in COUNTY_KEYS:
        out = [COUNTY_KEYS[token]]
        if token in ALIASES:                       # e.g. 'desmoines' is both a county and a city
            out = list(dict.fromkeys(ALIASES[token] + out))
        return out, "exact"
    if token in ALIASES:
        return ALIASES[token], "alias"
    if token.isdigit():
        v = int(token) % 1000
        return ([v], "fips") if v in IOWA_COUNTIES else ([], "unmatched")
    if len(token) >= 3:                           # unambiguous-or-region-resolved prefixes ('pol', 'buch')
        pre = [k for k in COUNTY_KEYS if k.startswith(token)]
        if pre and len(token) <= 5:
            return [COUNTY_KEYS[k] for k in pre], "prefix"
    if len(token) >= 4:
        keys = list(COUNTY_KEYS) + list(ALIASES)
        hits = difflib.get_close_matches(token, keys, n=4, cutoff=0.70)
        out = []
        for h in hits:
            out += [COUNTY_KEYS[h]] if h in COUNTY_KEYS else ALIASES[h]
        if out:
            return list(dict.fromkeys(out)), "fuzzy"
    return [], "unmatched"


def _candidates_conservative(token: str) -> tuple[list[int], str]:
    if token in MISSING_TOKENS:
        return [], "missing"
    if token in COUNTY_KEYS or token in ALIASES:
        out = list(dict.fromkeys(ALIASES.get(token, []) + ([COUNTY_KEYS[token]] if token in COUNTY_KEYS else [])))
        return out, ("exact" if token in COUNTY_KEYS else "alias")
    if token.isdigit():
        v = int(token)
        return ([v % 1000], "fips") if (v % 1000 in IOWA_COUNTIES and (v < 1000 or v // 1000 == 19)) else ([], "unmatched")
    if len(token) >= 4:
        ranked = sorted(((difflib.SequenceMatcher(None, token, k).ratio(), v) for k, v in COUNTY_KEYS.items()), reverse=True)
        if ranked[0][0] >= 0.85 and ranked[0][0] - ranked[1][0] >= 0.10:
            return [ranked[0][1]], "fuzzy"
    return [], "unmatched"


def assign_county(df: pd.DataFrame, rule: str = "permissive") -> pd.DataFrame:
    """Add columns: county_text_norm, county_fips, county_method, region_consistent.

    Rules
      * Normalise text (lower case, letters/digits only, drop trailing 'county').
      * Candidates from exact name, alias/city list, FIPS digits, or fuzzy match (difflib ratio >= 0.70; or a 3-5 letter prefix).
      * Keep the first candidate whose modal _REGION (same survey year) equals the respondent's _REGION.
        If no candidate is region-consistent the record is left unassigned (county_fips = NaN).
      * Refused / don't know / blank -> unassigned.
    Unassigned respondents still count toward 'Iowa overall'.

    rule='conservative' reproduces the audit_v2 rule for comparison: aliases must resolve to exactly one
    region-consistent county (otherwise unassigned); fuzzy matching only against county names with
    similarity >= 0.85 and a >= 0.10 lead over the next name; no prefix matching.
    Both rules are validated against _LLCPM13 (see polk_reference / county_validation).
    """
    df = df.copy()
    lookup = build_region_lookup(df)
    reg = {(r.year, r.fips): r.modal_region for r in lookup.itertuples()}
    tok = df["CPCOUNTY"].map(_norm)
    cache = {t: (_candidates(t) if rule == "permissive" else _candidates_conservative(t)) for t in tok.unique()}
    fips, method, consistent = [], [], []
    for y, t, r in zip(df["year"].to_numpy(), tok.to_numpy(), df["_REGION"].to_numpy()):
        cands, m = cache[t]
        chosen = np.nan
        ok = False
        okc = [c for c in cands if reg.get((y, c)) == r]
        if rule == "permissive" and okc:
            chosen, ok = okc[0], True                    # first region-consistent candidate
        elif rule == "conservative" and len(okc) == 1:
            chosen, ok = okc[0], True                    # must be unique
        elif rule == "conservative" and len(okc) > 1:
            m = m + "_ambiguous"
        if cands and not ok and not m.endswith("_ambiguous"):
            m = m + "_region_mismatch"
        fips.append(chosen); method.append(m); consistent.append(ok)
    df["county_text_norm"] = tok
    df["county_fips"] = pd.array(fips, dtype="Int64")
    df["county_method"] = method
    df["region_consistent"] = consistent
    df["county_name"] = df["county_fips"].map(IOWA_COUNTIES)
    return df


def add_geography(df: pd.DataFrame, nearby=NEARBY, metro=OTHER_METRO) -> pd.DataFrame:
    df = df.copy()
    f = df["county_fips"]
    df["geo"] = np.select([f.isin(POLK).fillna(False), f.isin(nearby).fillna(False),
                           f.isin(metro).fillna(False)],
                          ["Polk County", "Nearby counties", "Other metro counties"], default="Rest of Iowa")
    df.loc[f.isna(), "geo"] = "County unknown"
    return df


# ---------------------------------------------------------------------------------------------
# 4. Harmonisation
# ---------------------------------------------------------------------------------------------
def _first(df, cols):
    out = pd.Series(np.nan, index=df.index)
    for c in cols:
        if c in df:
            out = out.fillna(df[c])
    return out


def quit_weights(df: pd.DataFrame) -> pd.Series:
    """Analysis weight for the quit-attempt item, by year.
    - Full-sample years: _LLCPWT.
    - Single-version years (2022 Form A, 2024 Form B): that version's weight; other versions get NaN
      (the item was not asked of them, so they leave the design rather than becoming 'missing').
    - 2023 (asked on versions 1 and 2, not the single-version cell questionnaire QSTVER 20): CDC-style
      combined version weight  w = _LCPWTVk * n_k / (n_1 + n_2),  n_k = respondents on version k."""
    w = df["_LLCPWT"].astype(float).copy()
    for yr, vers in QUIT_VERSIONS.items():
        m = (df["year"] == yr).to_numpy()
        w[m] = np.nan
        n_tot = sum(int(df.loc[m, "QSTVER"].isin(q).sum()) for q in vers.values())
        for k, qst in vers.items():
            mk = m & df["QSTVER"].isin(qst).to_numpy()
            share = mk.sum() / n_tot if len(vers) > 1 else 1.0
            w[mk] = df.loc[mk, f"_LCPWTV{k}"].astype(float) * share
    return w


def quit_frame(df: pd.DataFrame, weight_rule: str = "version") -> pd.DataFrame:
    """Design frame for quit-attempt estimation: respondents whose questionnaire carried the item,
    weighted with w_quit. weight_rule='naive' uses _LLCPWT on the same records (sensitivity)."""
    d = df[df["w_quit"].gt(0)].copy()
    d["w"] = d["w_quit"] if weight_rule == "version" else d["_LLCPWT"].astype(float)
    return d


def harmonize(df: pd.DataFrame) -> pd.DataFrame:
    """Create analysis variables with consistent coding across 2011-2025."""
    df = df.copy()
    s3 = df["_SMOKER3"]
    # Outcomes ------------------------------------------------------------------
    df["current_smoker"] = np.where(s3.isin([1, 2]), 1.0, np.where(s3.isin([3, 4]), 0.0, np.nan))
    df["ever_smoker"] = np.where(s3.isin([1, 2, 3]), 1.0, np.where(s3 == 4, 0.0, np.nan))
    # Quit ratio: former / ever smokers (defined among ever smokers only)
    df["former_among_ever"] = np.where(s3 == 3, 1.0, np.where(s3.isin([1, 2]), 0.0, np.nan))
    # Past-year quit attempt among current smokers, 2011-2025, via the year-specific source item
    # (1 = yes, 2 = no; 7/9/blank -> missing). See QUIT_SOURCE / QUIT_VERSIONS.
    df["quit_source"] = df["year"].map(QUIT_SOURCE)
    q = pd.Series(np.nan, index=df.index)
    for yr, var in QUIT_SOURCE.items():
        m = (df["year"] == yr).to_numpy()
        if var in df:
            q[m] = df.loc[m, var]
    df["quit_attempt"] = np.where((df["current_smoker"] == 1) & (q == 1), 1.0,
                                  np.where((df["current_smoker"] == 1) & (q == 2), 0.0, np.nan))
    df["w_quit"] = quit_weights(df)
    # asked = the respondent's questionnaire version carried the item (structural eligibility, not response)
    df["quit_asked"] = df["w_quit"].gt(0)
    df["post_break"] = (df["year"] >= INSTRUMENT_BREAK).astype(float)
    df["complete_interview"] = df["DISPCODE"].isin([1100, 110]) if "DISPCODE" in df else True
    df["daily_smoker_among_current"] = np.where(s3 == 1, 1.0, np.where(s3 == 2, 0.0, np.nan))
    # Usually smokes menthol cigarettes, among current smokers (MENTCIGS; fielded in Iowa in 2023 only)
    mc = df.get("MENTCIGS", pd.Series(np.nan, index=df.index))
    df["menthol"] = np.where((df["current_smoker"] == 1) & (mc == 1), 1.0,
                             np.where((df["current_smoker"] == 1) & (mc == 2), 0.0, np.nan))

    # Demographics --------------------------------------------------------------
    age_lab = {1: "18-24", 2: "25-34", 3: "35-44", 4: "45-54", 5: "55-64", 6: "65+"}
    df["age_g"] = df["_AGE_G"]
    df["age_group"] = df["_AGE_G"].map(age_lab)

    sex = _first(df, ["_SEX", "SEX1", "SEX"])   # _SEX 2019+, SEX1 2018, SEX 2011-2017
    df["sex"] = sex.map({1: "Male", 2: "Female"})

    race = _first(df, ["_RACEGR4", "_RACEGR3", "_RACEGR2"])
    df["race_eth"] = race.map({1: "White, non-Hispanic", 2: "Black, non-Hispanic",
                               3: "Other/multiracial, non-Hispanic", 4: "Other/multiracial, non-Hispanic",
                               5: "Hispanic"})

    inc = pd.Series(np.nan, index=df.index, dtype=object)
    i2 = df.get("INCOME2"); i3 = df.get("INCOME3")
    if i2 is not None:
        m = df["year"] <= 2020
        inc[m & i2.isin([1, 2, 3, 4])] = "<$25k"
        inc[m & i2.isin([5, 6])] = "$25k-<50k"
        inc[m & (i2 == 7)] = "$50k-<75k"
        inc[m & (i2 == 8)] = "$75k+"
    if i3 is not None:
        m = df["year"] >= 2021
        inc[m & i3.isin([1, 2, 3, 4])] = "<$25k"
        inc[m & i3.isin([5, 6])] = "$25k-<50k"
        inc[m & (i3 == 7)] = "$50k-<75k"
        inc[m & i3.isin([8, 9, 10, 11])] = "$75k+"
    df["income"] = inc.where(inc.notna(), "Not reported")

    df["education"] = df["_EDUCAG"].map({1: "Less than high school", 2: "High school graduate",
                                         3: "Some college", 4: "College graduate"})
    mh = df["MENTHLTH"]
    df["freq_mental_distress"] = np.where(mh.between(14, 30), "14+ days", np.where(
        (mh == 88) | mh.between(0, 13), "0-13 days", None))
    return df


def design_columns(df: pd.DataFrame, weight="_LLCPWT") -> pd.DataFrame:
    """Year-specific strata and PSUs; weights divided by the number of pooled years when pooling."""
    df = df.copy()
    df["stratum"] = df["year"].astype(np.int64) * 10**7 + df["_STSTR"].astype(np.int64)
    df["psu"] = df["year"].astype(np.int64) * 10**11 + df["_PSU"].astype(np.int64)
    df["w"] = df[weight].astype(float)
    return df


# ---------------------------------------------------------------------------------------------
# 5. Survey estimators (Taylor linearisation)
# ---------------------------------------------------------------------------------------------
LONELY_PSU = "adjust"   # "adjust" (default) or "certainty" (v1 behaviour); see _var_from_scores


def _var_from_scores(z: np.ndarray, strata: np.ndarray, psu: np.ndarray) -> np.ndarray:
    """With-replacement stratified variance of a total of linearised scores.
    z: (n,) or (n,k). Returns scalar variance or (k,k) covariance."""
    z = np.asarray(z, float)
    one_d = z.ndim == 1
    Z = z[:, None] if one_d else z
    cols = [f"z{j}" for j in range(Z.shape[1])]
    d = pd.DataFrame(Z, columns=cols)
    d["h"] = strata; d["c"] = psu
    zc = d.groupby(["h", "c"], sort=False)[cols].sum()          # PSU totals
    g = zc.groupby(level=0)                                       # by stratum
    nh = g[cols[0]].transform("size").to_numpy()                  # PSUs per stratum
    dev = zc.to_numpy() - g.transform("mean").to_numpy()
    keep = nh > 1
    V = (dev[keep] * (nh[keep] / (nh[keep] - 1.0))[:, None]).T @ dev[keep]
    if LONELY_PSU == "adjust" and (~keep).any():
        # Lone-PSU strata (5 in this series: 2021, 2022, 2024): centre the PSU total at the grand mean
        # of all PSU totals (R survey: options(survey.lonely.psu = "adjust")). "certainty" adds nothing.
        u = zc.to_numpy()[~keep] - zc.to_numpy().mean(axis=0)
        V = V + u.T @ u
    return V[0, 0] if one_d else V


def domain_mean(df: pd.DataFrame, y: str, domain=None, return_scores=False):
    """Weighted proportion/mean of y within a domain, full-design linearised SE.
    df must contain columns w, stratum, psu. Records with missing y are outside the domain."""
    yv = df[y].to_numpy(float)
    dom = np.ones(len(df), bool) if domain is None else np.asarray(domain, bool)
    dom = dom & ~np.isnan(yv)
    w = df["w"].to_numpy(float) * dom
    W = w.sum()
    if W == 0:
        res = dict(est=np.nan, se=np.nan, n=0, wsum=0.0, neff=0.0)
        return (res, np.zeros(len(df))) if return_scores else res
    y0 = np.nan_to_num(yv)
    p = (w * y0).sum() / W
    z = w * (y0 - p) / W
    se = float(np.sqrt(_var_from_scores(z, df["stratum"].to_numpy(), df["psu"].to_numpy())))
    res = dict(est=p, se=se, n=int(dom.sum()), wsum=W, neff=float(W ** 2 / (w @ w)))
    return (res, z) if return_scores else res


def logit_ci(p, se, z=1.96):
    """Logit-transformed Wald CI (bounded in 0-1); falls back to Wald at p in {0,1}."""
    p = np.asarray(p, float); se = np.asarray(se, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        lp = np.log(p / (1 - p)); lse = se / (p * (1 - p))
        lo = 1 / (1 + np.exp(-(lp - z * lse))); hi = 1 / (1 + np.exp(-(lp + z * lse)))
    lo = np.where(np.isfinite(lo), lo, np.clip(p - z * se, 0, 1))
    hi = np.where(np.isfinite(hi), hi, np.clip(p + z * se, 0, 1))
    return lo, hi


def age_adjusted(df: pd.DataFrame, y: str, domain=None, std=STD_POP_2000, return_scores=False):
    """Direct age standardisation (2000 US standard, 6 age groups) with linearised SE that
    accounts for covariance between the age-specific estimates."""
    dom = np.ones(len(df), bool) if domain is None else np.asarray(domain, bool)
    est, z = 0.0, np.zeros(len(df))
    n = 0
    for g, s in std.items():
        r, zg = domain_mean(df, y, dom & (df["age_g"].to_numpy() == g), return_scores=True)
        if r["n"] == 0:
            res = dict(est=np.nan, se=np.nan, n=0)
            return (res, z) if return_scores else res
        est += s * r["est"]; z += s * zg; n += r["n"]
    se = float(np.sqrt(_var_from_scores(z, df["stratum"].to_numpy(), df["psu"].to_numpy())))
    wd = df["w"].to_numpy(float) * (dom & ~np.isnan(df[y].to_numpy(float)))
    res = dict(est=est, se=se, n=n, neff=float(wd.sum() ** 2 / (wd @ wd)) if wd.sum() > 0 else 0.0)
    return (res, z) if return_scores else res


def svy_glm(df: pd.DataFrame, y: str, X: pd.DataFrame, domain=None, family="linear", maxit=50):
    """Survey-weighted regression with stratified linearised sandwich variance.
    family: 'linear' (identity) or 'logit'. Domain records outside the domain contribute zero scores."""
    yv = df[y].to_numpy(float)
    Xv = np.column_stack([np.ones(len(df)), X.to_numpy(float)])
    names = ["Intercept"] + list(X.columns)
    dom = np.ones(len(df), bool) if domain is None else np.asarray(domain, bool)
    dom = dom & ~np.isnan(yv) & ~np.isnan(Xv).any(1)
    w = df["w"].to_numpy(float) * dom
    y0 = np.nan_to_num(yv); X0 = np.nan_to_num(Xv)
    if family == "linear":
        A = (X0 * w[:, None]).T @ X0
        b = np.linalg.solve(A, (X0 * w[:, None]).T @ y0)
        mu = X0 @ b
        U = X0 * (w * (y0 - mu))[:, None]
    else:
        b = np.zeros(X0.shape[1])
        for _ in range(maxit):
            mu = 1 / (1 + np.exp(-(X0 @ b)))
            v = mu * (1 - mu)
            A = (X0 * (w * v)[:, None]).T @ X0
            step = np.linalg.solve(A, (X0 * (w * (y0 - mu))[:, None]).sum(0))
            b = b + step
            if np.max(np.abs(step)) < 1e-10:
                break
        mu = 1 / (1 + np.exp(-(X0 @ b)))
        A = (X0 * (w * mu * (1 - mu))[:, None]).T @ X0
        U = X0 * (w * (y0 - mu))[:, None]
    B = _var_from_scores(U, df["stratum"].to_numpy(), df["psu"].to_numpy())
    Ainv = np.linalg.inv(A)
    V = Ainv @ B @ Ainv
    se = np.sqrt(np.diag(V))
    from scipy import stats
    zval = b / se
    out = pd.DataFrame({"coef": b, "se": se, "z": zval, "p": 2 * stats.norm.sf(np.abs(zval)),
                        "lo": b - 1.96 * se, "hi": b + 1.96 * se}, index=names)
    out.attrs["n"] = int(dom.sum())
    out.attrs["covariance"] = V
    return out


# ---------------------------------------------------------------------------------------------
# 6. Convenience wrappers
# ---------------------------------------------------------------------------------------------
def geo_masks(df: pd.DataFrame) -> dict:
    return {
        "Polk County": (df["geo"] == "Polk County").to_numpy(),
        "Nearby counties": (df["geo"] == "Nearby counties").to_numpy(),
        "Other metro counties": (df["geo"] == "Other metro counties").to_numpy(),
        "Iowa overall": np.ones(len(df), bool),
    }


def flag(n, se, est, min_n=50, max_rse=0.30, neff=None):
    """Reliability flag (analyst rule, not an official standard): n < 50, Kish effective n < 50, or RSE > 30%."""
    rse = se / est if est and est > 0 else np.inf
    return bool(n < min_n or rse > max_rse or (neff is not None and neff < min_n))


def annual_estimates(df: pd.DataFrame, y: str, years=None, adjust=False) -> pd.DataFrame:
    rows = []
    years = years or sorted(df["year"].unique())
    for yr in years:
        d = df[df["year"] == yr]
        for g, m in geo_masks(d).items():
            r = age_adjusted(d, y, m) if adjust else domain_mean(d, y, m)
            lo, hi = logit_ci(r["est"], r["se"])
            rows.append(dict(year=yr, geo=g, n=r["n"], est=r["est"], se=r["se"], lo=float(lo), hi=float(hi),
                             flag=flag(r["n"], r["se"], r["est"], neff=r.get("neff"))))
    out = pd.DataFrame(rows)
    out["geo"] = pd.Categorical(out["geo"], GEO_ORDER, ordered=True)
    return out.sort_values(["geo", "year"]).reset_index(drop=True)


def pooled(df: pd.DataFrame, years) -> pd.DataFrame:
    """Subset to pooled years and rescale weights by the number of years (BRFSS pooling convention)."""
    d = df[df["year"].isin(years)].copy()
    d["w"] = d["w"] / len(set(years))
    return d


def subgroup_table(df: pd.DataFrame, y: str, by: str, domain, periods: dict, adjust=False) -> pd.DataFrame:
    """Pooled-period estimates of y for each level of `by` within a domain (e.g. Polk County).
    adjust=True gives 2000-US-standard age-adjusted estimates."""
    rows = []
    for plab, yrs in periods.items():
        d = pooled(df, yrs)
        base = np.asarray(domain(d), bool)
        for lev in [l for l in d[by].dropna().unique()]:
            m = base & (d[by] == lev).to_numpy()
            r = age_adjusted(d, y, m) if adjust else domain_mean(d, y, m)
            lo, hi = logit_ci(r["est"], r["se"])
            rows.append(dict(period=plab, variable=by, level=lev, n=r["n"], est=r["est"], se=r["se"],
                             lo=float(lo), hi=float(hi), flag=flag(r["n"], r["se"], r["est"], neff=r.get("neff"))))
    return pd.DataFrame(rows)


def gap(df: pd.DataFrame, y: str, by: str, a, b, domain, years) -> dict:
    """Absolute difference (a - b) between two subgroups within the same pooled sample,
    with linearised SE that accounts for their covariance."""
    d = pooled(df, years)
    base = np.asarray(domain(d), bool)
    ra, za = domain_mean(d, y, base & (d[by] == a).to_numpy(), return_scores=True)
    rb, zb = domain_mean(d, y, base & (d[by] == b).to_numpy(), return_scores=True)
    se = float(np.sqrt(_var_from_scores(za - zb, d["stratum"].to_numpy(), d["psu"].to_numpy())))
    diff = ra["est"] - rb["est"]
    return dict(a=a, b=b, est_a=ra["est"], est_b=rb["est"], n_a=ra["n"], n_b=rb["n"], diff=diff, se=se,
                lo=diff - 1.96 * se, hi=diff + 1.96 * se,
                ratio=ra["est"] / rb["est"] if rb["est"] else np.nan)


def domain_total(df: pd.DataFrame, y: str, domain=None) -> dict:
    """Weighted total of y (e.g. number of adult smokers) in a domain, linearised SE."""
    yv = df[y].to_numpy(float)
    dom = np.ones(len(df), bool) if domain is None else np.asarray(domain, bool)
    dom = dom & ~np.isnan(yv)
    z = df["w"].to_numpy(float) * dom * np.nan_to_num(yv)
    se = float(np.sqrt(_var_from_scores(z, df["stratum"].to_numpy(), df["psu"].to_numpy())))
    return dict(est=z.sum(), se=se, n=int(dom.sum()))


def trend_slope(df: pd.DataFrame, y: str, domain, years) -> dict:
    """Average annual change (percentage points per year) from a survey-weighted linear probability
    model y ~ year, fitted to the pooled years with year-specific strata."""
    d = pooled(df, years)
    X = pd.DataFrame({"year_c": d["year"] - min(years)}, index=d.index)
    m = np.asarray(domain(d), bool)
    r = svy_glm(d, y, X, domain=m, family="linear").loc["year_c"]
    return dict(slope_pp=100 * r.coef, lo_pp=100 * r.lo, hi_pp=100 * r.hi, p=r.p)


def trend_or(df: pd.DataFrame, y: str, domain, years) -> dict:
    """Odds ratio per year from a survey-weighted logistic model y ~ year (relative annual change)."""
    d = pooled(df, years)
    X = pd.DataFrame({"year_c": d["year"] - min(years)}, index=d.index)
    r = svy_glm(d, y, X, domain=np.asarray(domain(d), bool), family="logit").loc["year_c"]
    return dict(or_per_year=np.exp(r.coef), lo=np.exp(r.lo), hi=np.exp(r.hi), p=r.p)


def divergence(df: pd.DataFrame, y: str, dom_a, dom_b, years) -> dict:
    """Difference in linear trends between two domains (A minus B), pp/year:
    y ~ year + A + A*year among A or B. A positive value means A declined more slowly (or rose faster)."""
    d = pooled(df, years)
    a = np.asarray(dom_a(d), bool); b = np.asarray(dom_b(d), bool)
    yc = (d["year"] - min(years)).to_numpy(float)
    X = pd.DataFrame({"year_c": yc, "A": a.astype(float), "A_x_year": a * yc}, index=d.index)
    r = svy_glm(d, y, X, domain=a | b, family="linear")
    t = r.loc["A_x_year"]
    return dict(diff_slope_pp=100 * t.coef, lo_pp=100 * t.lo, hi_pp=100 * t.hi, p=t.p)


def period_estimate(df: pd.DataFrame, y: str, domain, years, adjust=False) -> dict:
    d = pooled(df, years)
    m = np.asarray(domain(d), bool)
    return age_adjusted(d, y, m) if adjust else domain_mean(d, y, m)


def change_between(df, y, domain, years1, years2, adjust=False) -> dict:
    """Change in a pooled-period estimate between two non-overlapping periods (independent samples)."""
    r1 = period_estimate(df, y, domain, years1, adjust); r2 = period_estimate(df, y, domain, years2, adjust)
    diff = r2["est"] - r1["est"]; se = np.sqrt(r1["se"] ** 2 + r2["se"] ** 2)
    from scipy import stats
    return dict(est1=r1["est"], est2=r2["est"], n1=r1["n"], n2=r2["n"], diff=diff, se=se,
                lo=diff - 1.96 * se, hi=diff + 1.96 * se, p=2 * stats.norm.sf(abs(diff / se)),
                rel_change=diff / r1["est"])


def gap_change(df, y, by, a, b, domain, years1, years2) -> dict:
    """Did the a-vs-b gap widen or narrow between two periods? (difference-in-differences of prevalence)"""
    g1 = gap(df, y, by, a, b, domain, years1); g2 = gap(df, y, by, a, b, domain, years2)
    dd = g2["diff"] - g1["diff"]; se = np.sqrt(g1["se"] ** 2 + g2["se"] ** 2)
    from scipy import stats
    return dict(gap1=g1["diff"], gap1_se=g1["se"], gap2=g2["diff"], gap2_se=g2["se"], ratio1=g1["ratio"],
                ratio2=g2["ratio"], change=dd, se=se, lo=dd - 1.96 * se, hi=dd + 1.96 * se,
                p=2 * stats.norm.sf(abs(dd / se)), n_a1=g1["n_a"], n_b1=g1["n_b"], n_a2=g2["n_a"], n_b2=g2["n_b"])


# ---------------------------------------------------------------------------------------------
# 7. v3 additions: county validation against the county raking group, segmented trends, BH
# ---------------------------------------------------------------------------------------------
def polk_reference(df: pd.DataFrame) -> pd.Series:
    """Polk membership from _LLCPM13, the 'counties' raking margin (2013-2025). In every year Polk is its
    own raking category; its code changes (1, 2 or 3), so it is identified each year as the category holding
    most text-assigned Polk respondents. The margin is built by the state from its county code (reported or
    imputed), independently of CPCOUNTY text. NaN in 2011-2012 (no county margin)."""
    ref = pd.Series(np.nan, index=df.index)
    for yr, g in df[df["year"] >= 2013].groupby("year"):
        code = g.loc[g["county_fips"].eq(153).fillna(False), "_LLCPM13"].mode()
        if len(code):
            ref[g.index] = g["_LLCPM13"].eq(code.iat[0]).astype(float)
    return ref


def county_validation(df: pd.DataFrame, assigned_col: str = "county_fips", ref_col: str = "polk_ref") -> pd.DataFrame:
    """Sensitivity and positive predictive value of text-assigned Polk against the raking-margin reference."""
    rows = []
    for yr, g in df[df[ref_col].notna()].groupby("year"):
        ref = g[ref_col].eq(1); a = g[assigned_col].eq(153).fillna(False)
        rows.append(dict(year=yr, reference_polk=int(ref.sum()), assigned_polk=int(a.sum()), true_pos=int((a & ref).sum()),
                         false_pos=int((a & ~ref).sum()), ref_unassigned=int((ref & g[assigned_col].isna()).sum()),
                         ref_other_county=int((ref & g[assigned_col].notna() & ~a).sum()),
                         sensitivity=(a & ref).sum() / ref.sum(), ppv=(a & ref).sum() / a.sum()))
    return pd.DataFrame(rows)


def segmented_trend(df: pd.DataFrame, y: str, domain, years=YEARS, brk=INSTRUMENT_BREAK) -> pd.DataFrame:
    """y ~ year + post + post x (year - brk): pre-break slope, level shift at the break, slope change.
    Used for the quit-attempt series, whose source item moved from the core to a state-added section in 2021."""
    d = pooled(df, years)
    yc = (d["year"] - min(years)).to_numpy(float); post = (d["year"] >= brk).to_numpy(float)
    X = pd.DataFrame({"year_c": yc, "post": post, "post_x_year": post * (d["year"] - brk).to_numpy(float)}, index=d.index)
    r = svy_glm(d, y, X, domain=np.asarray(domain(d), bool), family="linear")
    lin = svy_glm(d, y, X[["year_c"]], domain=np.asarray(domain(d), bool), family="linear")
    out = r.loc[["year_c", "post", "post_x_year"]].copy()
    # The after-2021 slope is a linear contrast, including covariance between
    # the pre-period slope and the slope-change coefficient.
    L = np.array([0., 1., 0., 1.])
    value = float(L @ r.coef.to_numpy())
    se = float(np.sqrt(L @ r.attrs["covariance"] @ L))
    from scipy.stats import norm
    out.loc["post_slope"] = [value, se, value / se,
                             2 * norm.sf(abs(value / se)), value - 1.96 * se, value + 1.96 * se]
    out.loc["single_linear_slope"] = lin.loc["year_c"].values
    return out


def bh(p) -> np.ndarray:
    """Benjamini-Hochberg q-values."""
    p = np.asarray(p, float); n = np.isfinite(p).sum(); q = np.full(len(p), np.nan)
    idx = np.flatnonzero(np.isfinite(p)); order = idx[np.argsort(p[idx])]
    ranked = p[order] * n / np.arange(1, n + 1)
    q[order] = np.minimum(1, np.minimum.accumulate(ranked[::-1])[::-1])
    return q


# ---------------------------------------------------------------------------------------------
# 8. v5 additions: county direct estimates for benchmarking, sex masks, sample-size planning
# ---------------------------------------------------------------------------------------------
NCI_REFERENCE = "reference/nci_sae_county_2021_2023.csv"   # relative to the analysis folder
NCI_YEARS = [2021, 2022, 2023]


def mask(d: pd.DataFrame, col: str, value) -> np.ndarray:
    """Boolean numpy mask that treats missing values as False."""
    return d[col].eq(value).fillna(False).to_numpy(bool)


def county_direct(df: pd.DataFrame, years=NCI_YEARS, y: str = "current_smoker", sexes=("Both", "Male", "Female")) -> pd.DataFrame:
    """Direct pooled estimate of y for every text-assigned county (weights / number of years; full-design
    linearised SE). `wpop` is the weighted adult count (per average year) among respondents with y observed,
    used only as a relative population weight when averaging county values."""
    d = pooled(df, years)
    rows = []
    for sex in sexes:
        sm = np.ones(len(d), bool) if sex == "Both" else mask(d, "sex", sex)
        for fips in sorted(d["county_fips"].dropna().unique()):
            m = sm & mask(d, "county_fips", fips)
            r = domain_mean(d, y, m)
            lo, hi = logit_ci(r["est"], r["se"])
            rows.append(dict(sex=sex, fips=19000 + int(fips), county=IOWA_COUNTIES.get(int(fips), str(fips)),
                             n=r["n"], neff=r["neff"], direct=100 * r["est"], se=100 * r["se"],
                             lo=100 * float(lo), hi=100 * float(hi),
                             wpop=float(d.loc[m & d[y].notna().to_numpy(), "w"].sum())))
    return pd.DataFrame(rows)


def kish_deff(w) -> float:
    """Kish design effect due to unequal weighting, 1 + CV^2 of the weights (ignores clustering)."""
    w = np.asarray(w, float); w = w[np.isfinite(w) & (w > 0)]
    return float(len(w) * (w @ w) / w.sum() ** 2) if len(w) else np.nan


def n_for_halfwidth(p: float, h: float, z: float = 1.96) -> float:
    """Effective sample size for a 95% CI half-width of h (proportion scale) around p."""
    return z ** 2 * p * (1 - p) / h ** 2


def n_for_rse(p: float, rse: float = 0.30) -> float:
    """Effective sample size for a relative standard error of at most `rse` around p."""
    return (1 - p) / (rse ** 2 * p)


def n_two_prop(p1: float, p2: float, alpha: float = 0.05, power: float = 0.80) -> float:
    """Effective sample size per group to detect p1 vs p2 (two-sided test, equal groups)."""
    from scipy import stats
    za, zb = stats.norm.isf(alpha / 2), stats.norm.isf(1 - power)
    pbar = (p1 + p2) / 2
    num = za * np.sqrt(2 * pbar * (1 - pbar)) + zb * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return float(num ** 2 / (p1 - p2) ** 2)
