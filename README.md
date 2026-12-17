# ACDC Data Mining Project

Customer segmentation for Amazing Creative Desk Coworking (ACDC).

Data Mining, Nova IMS, 2026/2027.

[Exploratory analysis and feature engineering notebook](notebooks/Group21_EDA_Code.ipynb)

## Intermediate submission

Submission title: **Group 21**. Only one group member needs to upload the files. Per the supplied Moodle upload instructions, use these sections:

- **Code:** [Group21_EDA_Code.ipynb](delivery/Group21_EDA_Code.ipynb).
- **Slides:** `Group21_EDA_Slides.pdf`, after the colleague finishes updating the presentation. The PDF currently in `delivery/` is the earlier core presentation.
- **OPTIONAL Bonus:** [Group21_EDA_Bonus_Code.zip](delivery/Group21_EDA_Bonus_Code.zip), containing the external dashboard source, dependencies, instructions, tests and a preview. The anomaly-detection bonus is already inside the main notebook and does not need to be submitted twice. Both bonus locations are explicitly stated at the beginning of the notebook.

`Group21_EDA_ParaColegas.zip` is a local sharing package with data, not the required Moodle bonus-code filename. The code-only bonus archive expects the separately submitted main notebook and the original course CSV; its README explains the folder layout and execution steps.

The [editable presentation](slides/Group21_EDA_Slides.pptx) is kept separately. The PDF contains the cover and five content slides. The 4 November core-delivery check reran the original 68 notebook code cells in a clean kernel, independently reproduced the numerical slide claims from the raw CSV, and inspected all six rendered slides. The presentation's sensitivity-chart rounding was aligned with the notebook table. A detailed local review record is retained in `.local/`, which is ignored by Git.

The notebook now includes both optional intermediate bonuses: multidimensional anomaly detection and a local interactive EDA dashboard. The existing PDF/PPTX retain the core presentation; [suggested bonus slide wording](slides/BONUS_SLIDE_NOTE.md), the [anomaly figure](slides/assets/Group21_Bonus_Anomalies.png) and a [dashboard screenshot](slides/assets/Group21_Dashboard.png) are supplied for the group to integrate within the five content slides.

The notebook includes the ACDC business context, documented data cleaning, distributions and relationships, comparisons within plans and account types, service-use patterns, recorded membership trends, and sensitivity to the flagged revenue pattern. Engineered features cover last-period plan utilization and the number of reported services used. Economic comparisons use observed nonnegative revenue, with coverage and exclusions reported explicitly. The closing sections assess candidate features and redundancy, state provisional profile hypotheses, and explain limitations to address before clustering.

All 12 notebook figures use plain white backgrounds without grid lines and a distinct blue/orange/green palette. Boxplots have filled boxes with dark medians and outlines; anomaly points also use different marker shapes. The visual update preserved every numerical text result. [PNG exports for the slides](slides/assets/notebook/) are available alongside the notebook outputs.

## Optional anomaly bonus

The bonus uses Isolation Forest on log-transformed nonnegative revenue, utilization and service variety. It scores 14,318 members and flags 144 at a chosen 1% review budget. Of these, 66 also have the existing zero-revenue/recency-999 pattern. The analysis includes member profiles, a two-panel plot, example cases, threshold sensitivity and a second random seed. Flags are exploratory: all 15,450 members remain in the main dataset. This is an extension of the course's data-quality workflow; Isolation Forest goes beyond the Lab 06 IQR/manual examples. See the notebook for the method reference and limitations.

## Optional interactive dashboard bonus

The [Streamlit app](dashboard/app.py) lets users filter by current plan, account type and review cohort; explore revenue and utilization distributions; compare service-use proportions and plan summaries; find individual member IDs; and download the selected records. Indicators report their available sample sizes. Revenue summaries use observed nonnegative values, undefined ratios remain missing, and service percentages use all members in the selected group. Anomaly flags retain the notebook's original scoring scope, rather than being refitted after a filter.

Run all notebook cells first. The final dashboard section exports all 15,450 prepared members to the local, Git-ignored `data/processed/acdc_dashboard.csv`. This preserves the existing cleaning decisions and nullable anomaly flags. Regenerate it after updating the data or analysis. Then run these commands from the repository root:

```bash
python -m pip install -r requirements-dashboard.txt
python -m streamlit run dashboard/app.py
```

Open the local address printed by Streamlit, normally `http://localhost:8501`. The dataset stays local; the dashboard is not deployed to a public website. For a short demonstration, select Private Office, compare its revenue/utilization coverage, reset the filters, select Anomaly Review Candidates, then search a member ID in the second tab. Clearing all plans shows an empty-selection message.

Dashboard dependencies are pinned to the tested Streamlit 1.58.0 and Plotly 6.7.0. Data/interaction tests cover the full sample, plan/account intersections, service denominators, anomaly coverage, reset/empty selections, member lookup and revenue scale. To rerun them after exporting data:

```bash
python -m pip install pytest
python -m pytest tests/test_dashboard.py -q
```

## Files

- `notebooks/`: project analysis notebooks.
- `dashboard/`: interactive app and descriptive-data helpers.
- `dendrogram_app/`: Deliverable 2 bonus, the interactive multi-view dendrogram.
- `report/`: drafts for the Deliverable 2 report (bonus write-up and annexes). Its two figures are the fuzzy notebook's Sections 4 and 5 figures, exported at 200 dpi.
- `tests/`: tests of the two apps.
- `slides/`: editable presentation.
- `delivery/`: final notebook and PDF for submission.
- `data/raw/`: original dataset, stored locally and ignored by Git.
- `requirements.txt`: Python dependencies.

## Setup

```bash
python -m pip install -r requirements.txt
python -m jupyterlab
```

Place `acdc_dataset.csv` in `data/raw/` before running the analysis.

Open `notebooks/Group21_EDA_Code.ipynb` in JupyterLab. Its relative data path assumes that the kernel working directory is `notebooks/`. Restart the kernel, run all cells and save the notebook to retain visible outputs.

All 76 code cells, including both bonuses, were executed successfully in a new virtual environment installed from the updated `requirements.txt` on 4 November 2026: Python 3.14.6, pandas 3.1.0, NumPy 2.5.4, scikit-learn 1.9.0 and Matplotlib 3.11.2. Outputs are saved in both notebook copies. Checks confirmed preservation of the main dataset and original analytical results, feature calculations, anomaly eligibility, score direction, profile summaries, threshold sensitivity and fixed-seed reproducibility. The dashboard export preserves every member and keeps 1,132 unscored anomaly flags missing. Matplotlib 3.10 or newer is required for the boxplot orientation argument. The tested scikit-learn version is pinned to support reproducing the anomaly results.

Group 21: João Frade (20260557), Alfredo Soudo (20260591), and Maria Coutinho (20260657). Profile hypotheses are provisional and do not represent fitted clusters.

## Deliverable 2: clustering

[The clustering notebook](notebooks/Group21_Clustering_Code.ipynb) has two parts. Part A (Sections 1–12) turns the raw export into one row per member and into the inputs of each segmentation perspective. Part B (Sections 13–18) segments the members from each perspective, merges them and answers the guideline questions. Run it from the repository root or from `notebooks/`, with the original CSV in `data/raw/`. The whole notebook takes a little over two minutes, of which Part A takes about ten seconds.

### Part A: preparing the members

- **15,000 members.** Besides the 15 repeated rows, 450 IDs (CW015001–CW015450) are copies of other member records with at most two perturbed attributes. They are removed and the copy-to-member map is kept.
- **Field meanings checked against the records.** The reference (extraction) date is inferred as 2024-01-01. An end date of 1970-01-01 means no end was recorded: the membership was apparently open. A recorded end is the *first* end, not a confirmed departure. `days_since_last_visit` counts the days since the last badge swipe at the end of the observed window (first end or 2024-01-01). Its value 999 is a placeholder recomputed from the dates. The last period lasts 61 days, but the export does not date it, and its visit count does not line up with the last swipe.
- **Repairs only where the evidence shows the correct value:**
  - revenue in cents (83, plus one pending case with an unknown plan);
  - meeting hours in minutes (19);
  - weekly visits ten times too high (50);
  - invalid plan days and end dates (two impossible tenures are bounded by the dates).

  Doubtful cases are only flagged. Every repair and imputation is logged per member with its original and prepared value.
- **Revenue.** Zero, negative and missing revenue (18% of members) is treated as unknown, not €0. It is imputed by KNN on the revenue drivers (about 1% median error on hidden values; wider tails in full-time and private-office plans) for later projection. Part B fits the value segments on the 12,227 reference members and places the other 2,773 afterwards. For unknown five-day plans, validation and final imputation both use the mean price level of the two compatible plans.
- **Three perspectives:**
  - value: log monthly revenue and tenure; alternative adds renewals;
  - behavior: utilization and meeting, event and guest-pass intensity; alternative adds inactivity;
  - support-service needs: five 0/1 flags.

  Only the value and behavior matrices are standardised (StandardScaler; the value scaling is learned on the reference set). The service flags stay 0/1. All 15,000 members have complete inputs in every matrix.
- **First business signals (Section 5).** Before any clustering, the prepared data show:
  - 1,453 dormant memberships (apparently open, recording more than 90 days since the last badge swipe; the swipe date agrees for 1,439, an independent check for 1,249 of them, while 14 carry an impossible date): 63% of the open memberships old enough to be dormant. For 215 of them the last-period visit count shows no visit either; the other 1,238 record one to five visits in a window the export does not date. The export attributes revenue to them up to the reference date, and they hold a third of the summed monthly revenue of the apparently open memberships with recorded revenue (the 215: 4.6%). Only ACDC's billing and access records can tell whether they still pay and come, so they are the first group to check, starting with the 215;
  - an early end (a first end within 90 days) for 29.8% of the members followed for at least 90 days;
  - a wave of 1,731 starts in late 2023;
  - a tenure that is only a lower bound for the 575 members who start on the first day of the data.

  Part B reproduces these patterns in its segments (see below).

The notebook writes `data/processed/preclustering/Group21_PreClustering_Data.zip` (ignored by Git). It contains:

- the member table;
- the five matrices (main and alternative);
- the scaling parameters;
- the duplicate map;
- the repair log, by rule and by member.

### Part B: segmentation

- **Value (Section 13).** K-means and Ward with four segments, fitted on the 12,227 reference members, find similar spend × tenure profiles with different borders (ARI 0.778). K-means is kept because it is far more stable on subsamples (median ARI 0.992 against 0.751). 512 of the 2,765 members with imputed revenue would change segment under another plausible estimate and are flagged. Ward is the best of the four linkages of Lab 08 (R² 0.772 at four segments). A Gaussian mixture (its BIC keeps falling up to eight components) and mean shift (6 to 22 groups, depending on the bandwidth) settle on no natural number of groups within the settings tested: the four segments are a choice made for use and stability.
- **Behavior (Section 14).** K-means with four and five inputs, Ward with five (again the best of the four linkages), DBSCAN, HDBSCAN and a self-organizing map are compared. K-means on five inputs with six segments is kept. Its Long absence segment (1,669 members, 87% dormant) holds every dormant membership; this rests on the recorded days since the last swipe (Section 16.5 sets them to 61 where the undated visit count records visits). Across a small grid, DBSCAN finds one dominant dense group and no second group as large as a segment; with eps = 0.5 and min_samples = 10 it labels 98% of the Event organisers as noise. HDBSCAN, which lets the density vary between groups, labels 42–69% of the members as noise.
- **Support services (Section 15).** Average linkage with the Jaccard distance on the 32 flag combinations, compared with K-means, gives six profiles: one per anchor service plus no support service. The profiles depend on the tie order, so they personalise offers instead of entering the merge. A priority rule (storage, then mail handling, phone booths, day passes and print) reproduces the profile of 99.65% of the members: one anchor service per member.
- **Merge (Section 16).** The value × behavior combinations are merged by size-weighted Ward. The merge is fitted on the reference members and then frozen. It gives six final segments (R² 0.652; median ARI 0.996 when value, behavior and merge are refitted on subsamples, and a lowest median Jaccard index of 0.990 across the segments), with five and seven kept as documented alternatives. K-means directly on the seven inputs separates slightly better (silhouette 0.358 against 0.337) but is less stable (median ARI 0.954, or 0.970 with 50 initialisations) and splits the Guest hosts. Judged in the same space, a three-perspective merge fits worse (R² 0.463 against 0.481 over the three blocks). Under at least one other revenue estimate, 212 members with imputed revenue would change final segment or have none; they are flagged. Setting the days since the last visit to 61 for the 1,238 dormant memberships whose last-period count records visits (as if the undated count covered the final 61 days) keeps 95.6% of the members in the same final segment (ARI 0.932), although Dormant long-standing then also takes in 403 long-standing members who use their plan little but are not dormant, and 179 of the 486 open Established high spenders change segment; those of them with reference revenue hold 43.8% of the historical monthly revenue of the open Established high spenders with reference revenue.
- **Final segments (Section 17).** The six segments and their sizes:
  - Core desk users (5,344);
  - Short-stay light users (4,838);
  - Established high spenders (1,596);
  - Dormant long-standing (1,415);
  - Guest hosts (1,043);
  - Event organisers (764).

  Each segment card gives the historical members, the members apparently open on 2024-01-01, those eligible for the proposed action (2,917 of the 3,837 open members) and a success measure. With the billing check and onboarding, which apply across segments, the rules cover 3,659 open members: 1,453 only through the billing check, an internal verification, and 2,206 (57.5%) through onboarding or an offer; 281 get onboarding before their segment's offer. Counted once per open member, the first step is the billing check for 1,453, onboarding for 1,528 and an offer now for 678 (486 Established high spenders, 117 Guest hosts, 42 hot-desk members near their limit and 33 Event organisers). Event-space hours and days since the last swipe separate the segments most (R² 0.786 and 0.731, input by input), meeting-room hours least (0.459). Guest hosts have the least clear border (mean silhouette 0.088) but are reproduced on refits (median Jaccard 0.990). Holm-corrected tests show an association with country group, which the plan mix alone does not account for (within-plan permutation: none of 999 shuffles reaches the observed value, Monte Carlo p = 0.001), and no evidence of a difference by account type or age. A decision tree of depth 4, fixed for readability, reproduces the segments for 89.0% of held-out members (88.1% in cross-validation on the training members).
- **Answers to the guideline questions (Section 18).** This section ranks the opportunities by priority, starting with a billing check of the 1,453 dormant memberships, the 215 where both absence signals agree first. It also covers integration challenges and limitations.

Part B writes `data/processed/clustering/Group21_Segments.csv` (ignored by Git). It holds, for each member, the value segment, behavior segment, service profile and final segment, plus 9 flags (13 columns): the actions' rules (billing check, the 215 to check first, onboarding, eligibility for the segment's action), apparent status, whether the revenue was recorded, and whether the value or final segment depends on the revenue estimate.

[The review of the preparation](review/Group21_PreClustering_Review.md), in Portuguese, records the changes since Deliverable 1, the three review rounds, the business signals added afterwards, the Part B results, their review, the content-closure review, the stress test, the final verification of 14 December, the bonus components of 16 December and their review. Earlier versions are kept locally: the first draft in `.local/precluster-backup-2026-12-02/` and the reviewed version in `.local/precluster-backup-2026-12-03/`.

Tested on 14 December 2026 with Python 3.14.6, pandas 3.1.0, NumPy 2.5.4, scikit-learn 1.9.0, SciPy 1.18.1, Matplotlib 3.11.2 and MiniSom 2.3.6 (added to `requirements.txt` for the self-organizing map). In that run, all 65 code cells executed in order without errors or warnings, from the repository root and from `notebooks/`. Part A's processed files and the segment file are identical to those of the previous version, so every member keeps its segments, and the code cells whose code did not change gave the same outputs (the value scatter chart differs by a few pixels between any two runs). The orientation of the self-organizing map is fixed in the code, so the map does not depend on the signs that the linear-algebra library gives its principal components.

### Deliverable 2 bonus components

The guidelines allow up to two bonus options. Both use the files that the clustering notebook writes, so run it first.

- **Fuzzy clustering** ([notebook](notebooks/Group21_Bonus_FuzzyClustering.ipynb), [two-page draft](report/Group21_Bonus_FuzzyClustering.md)). Fuzzy c-means, written in NumPy, works in the space of the merge.
  - **Number of clusters.** The validity indices settle on no number of clusters: the normalised partition coefficient prefers two, the Xie–Beni index five.
  - **Best soft solution found.** With six clusters it keeps four of the six segments, splits Core desk users by tenure and spend, and leaves Guest hosts without a centre (ARI 0.684 with the final segments, against 0.827 for K-means).
  - **Membership at the six segments' centres.** 68.8% of the members hold a majority in their segment, from 96% in Dormant long-standing to 23% in Guest hosts; 31.2% are contested.
  - **Actions.** 73.7% of the 2,917 eligible open members hold a majority. The soft audience (the sum of their memberships) measures closeness to the segment's profile, not buyers. The hosting bundle's audience is the weakest (11 of 218, 5.0%), so the draft proposes a pilot, against a control group, on the 232 open members with guest passes on record who need no billing check or onboarding first (112 Guest hosts, 120 others).

  The notebook runs in about 40 seconds, from the repository root or from `notebooks/`, and writes no file. Each run of fuzzy c-means stops with an error unless it converges within 2,000 iterations.
- **Interactive multi-view dendrogram** ([app](dendrogram_app/app.py), [instructions and video script](dendrogram_app/README.md)). A Streamlit app with six trees: the clustering notebook's four perspectives (value, behavior, services and the final segments) and two exploratory ones (demographic: age band × country; temporal: tenure × days without a visit).
  - **Navigation.** Click to open any cluster, move the cut and switch perspective; each perspective keeps its own cut and comparison.
  - **Comparison.** Compare a cluster, or a cut, with another perspective or with plan, account type, age band, country and industry.
  - **Faithful to the notebook.** The services and final trees reproduce the notebook's six profiles and six segments exactly. The value and behavior trees start from sub-groups and agree with the notebook's segments at ARI 0.922 and 0.878; the agreement depends on the number of sub-groups, which the app reports. The exploratory trees have no partition to compare with: their first cut is the largest jump in merging height between three and six groups. `tests/test_dendrogram.py` checks all of this and drives the app.

  Install `requirements-dashboard.txt` first, then run `python -m streamlit run dendrogram_app/app.py`. The guidelines also ask for a video of at most five minutes, to be recorded by the group; the app's README has a script.

Tested on 17 December 2026 with the environment above plus Streamlit 1.58.0 and Plotly 6.7.0. The fuzzy notebook ran without errors from both folders, with identical outputs, and `python -m pytest tests -q` passed all 11 tests (3 for the Deliverable 1 dashboard, 8 for the dendrogram; without the clustering notebook's files, 6 of the dendrogram's tests are skipped).
