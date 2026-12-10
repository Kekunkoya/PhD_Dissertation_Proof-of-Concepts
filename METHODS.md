# HSAN household lookalike screen: methods and results (public survey data)

**Purpose.** Test whether renters already behind on rent show a pattern that identifies similar households. Not PA 211 data. Separate from the county HSAN score (STGNN + opinion dynamics).

**Data.** U.S. Census Bureau. (2024). *Household Pulse Survey public use files* [Data set]. https://www.census.gov/programs-surveys/household-pulse-survey/data.html. Nine waves (Week 52, 56, 60, 63; Phase 4 Cycles 01, 03, 05, 07, 09; 2022-2024). 126,429 renter households; 12,048 (9.5% unweighted; 11.8% weighted) not caught up on rent. PA: 3,192 renters; NY: 3,855.

**Outcome.** RENTCUR = 2 (not caught up on rent). EVICT, TMNTHSBHND and RENTCHNG excluded as outcome-adjacent.

**Features (11, non-demographic).** Income band, expense difficulty, food sufficiency, any paid work, lost employment income, energy cutbacks, unsafe temperature, distress (mean of anxiety and depressed-mood items), household size, children, education. Race, ethnicity, sex, age: audit only.

**Models.** Logistic regression (deployed), random forest (300 trees), histogram gradient boosting (scikit-learn 1.5.2), single-item rule baselines. Survey weights (normalized within wave). 300-rep bootstrap 95% CIs.

**Held-out weighted AUC.**

| Split | Test n (behind) | Rule (expense difficulty) | LR | RF | GB |
|---|---|---|---|---|---|
| S1: train outside PA/NY 2022-23, test PA+NY 2024 | 4,019 (415) | 0.690 | 0.730 | 0.735 | 0.752 |
| S2: train outside PA/NY, test PA+NY all waves | 7,047 (771) | 0.713 | 0.761 | 0.769 | 0.781 |
| S3: train 2022-23 all states, test 2024 all states | 70,870 (6,824) | 0.721 | 0.771 | 0.776 | 0.786 |

**Deployed output.** Percentile among PA+NY renters and observed band rates (share behind on rent): 0-50th 4.0%; 50-70th 11.6%; 70-80th 15.9%; 80-90th 23.1%; 90-100th 38.9%. Probabilities are under-calibrated in PA/NY and are not shown.

**Audit (S1, flag = top 20%).** Flag rates and AUC differ by group (e.g., Hispanic flag rate 40.4% vs White 22.1%; AUC 0.666 vs 0.805). Review required before any non-research use.

**Limits.** Self-reported outcome; state-level geography (no county identifier); survey ended September 2024; modest AUC; not for individual decisions.

**Code.** `household_code/step1_build.py` to `step4_deploy.py`. Figure: `hsan_household_public_survey_validation.png`.


## v18: Yes or No answer at 30, 60, 90, 180, 365 days
**Outcome.** Any-crisis referral flag at a later Housing Agency contact within h days (same label as v13). **Model.** XGBoost (200 trees, depth 4 intake-only, depth 5 full-history). **Cutoff.** Fit on contacts to Aug 2023 with the last 20 percent (by time, with a gap) as validation; cutoff = highest score that keeps validation recall >= 0.65; model refit on all pre-2025 contacts with complete follow-up; scored on 2025 to 2026 (test). Test AUC reproduced: full 0.916/0.913/0.910/0.900/0.873; intake 0.895/0.894/0.891/0.883/0.861.

| Model | Horizon | Cutoff | Test flag rate | Share Yes | Recall | Precision | Specificity | NPV |
|---|---|---|---|---|---|---|---|---|
| full | 30 d | 0.091 | 0.030 | 0.114 | 0.696 | 0.182 | 0.904 | 0.990 |
| intake | 30 d | 0.083 | 0.030 | 0.136 | 0.682 | 0.148 | 0.880 | 0.989 |
| full | 60 d | 0.119 | 0.034 | 0.101 | 0.638 | 0.215 | 0.918 | 0.986 |
| intake | 60 d | 0.101 | 0.034 | 0.131 | 0.664 | 0.173 | 0.888 | 0.987 |
| full | 90 d | 0.127 | 0.038 | 0.106 | 0.640 | 0.227 | 0.915 | 0.985 |
| intake | 90 d | 0.102 | 0.038 | 0.144 | 0.682 | 0.178 | 0.877 | 0.986 |
| full | 180 d | 0.102 | 0.046 | 0.189 | 0.811 | 0.195 | 0.840 | 0.989 |
| intake | 180 d | 0.094 | 0.046 | 0.204 | 0.789 | 0.177 | 0.824 | 0.988 |
| full | 365 d | 0.137 | 0.055 | 0.151 | 0.640 | 0.234 | 0.877 | 0.976 |
| intake | 365 d | 0.121 | 0.055 | 0.182 | 0.694 | 0.211 | 0.848 | 0.979 |

**Limits.** Low precision at these cutoffs; label is a recorded flag; people who never return are not seen; regional recording differences; deployed trees refit on all data (xgboost 3.2.0 here; the exported tree values in the app come from the earlier v13 export), so shares marked Yes can differ slightly; human review required. Code: `analysis/v18_yesno/feats.py`, `thr.py`.


## v18 household Yes or No (top of Household tab)
- Score: household lookalike percentile (public Census Household Pulse, PA + NY renters, n = 7,047; 771 behind on rent, 14.6%). Not the STGNN + opinion-dynamics county score.
- Yes if percentile >= 70 (cutoff set before looking at results; matches the existing rental-help rule). At this cutoff: 541 of 771 behind-on-rent renters flagged (recall about 70%); 2,114 renters flagged (precision about 26%); below the cutoff 4,933 renters, 230 behind (about 95% not behind).
- Observed share behind on rent by percentile band: 0-50th 4.0%, 50-70th 11.6%, 70-80th 15.9%, 80-90th 23.1%, 90-100th 38.9%. These are band rates, not probabilities for one household.
- No 30/60/90-day household prediction: the survey outcome is "behind on rent now" (cross-sectional). A time-horizon household prediction needs follow-up data (planned 2027 pilot).
- Does not meet the precision target (> 0.60). Human review required.
