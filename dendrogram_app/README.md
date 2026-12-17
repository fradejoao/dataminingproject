# Multi-view Dendrogram (Deliverable 2 bonus)

A Streamlit app for the bonus option *Interactive Dendrogram for Multi-view Clustering*. It shows the hierarchical clustering of the 15,000 members in six perspectives: the four of the clustering notebook (value, behavior, services and the final segments) and two exploratory ones (demographic and temporal). The user can open any cluster of a tree and compare clusters across perspectives and with descriptive variables.

## Run it

1. From the repository root, install the packages once:

   ```bash
   python -m pip install -r requirements-dashboard.txt
   ```

2. Run `notebooks/Group21_Clustering_Code.ipynb`. It writes the two files the app reads, both ignored by Git:
   * `data/processed/preclustering/Group21_PreClustering_Data.zip`;
   * `data/processed/clustering/Group21_Segments.csv`.
3. From the repository root, start the app:

   ```bash
   python -m streamlit run dendrogram_app/app.py
   ```

4. Open the local address that Streamlit prints, normally `http://localhost:8501`. The data stay on the computer. The first load builds the six trees in a few seconds.

The tests check the trees and drive the app:

```bash
python -m pip install pytest
python -m pytest tests/test_dendrogram.py -q
```

They take about 6 seconds. Without the notebook's two files, the two tests that need no data still run and the other six are reported as skipped.

## What it does

| Guideline requirement | In the app |
|---|---|
| Hierarchical clustering across multiple data perspectives | Six trees: the four perspectives of the clustering notebook and two exploratory ones (next sections). |
| Clickable tree navigation with cluster detail expansion | Click any node to open it, or use the buttons *Up to the parent*, *Open the upper part* and *Open the lower part*, or the picker of the clusters at the cut. The open cluster's members are shaded in the tree. Below the tree, the cluster's details: members, how many were apparently open on 2024-01-01, its main segment and its composition. Its profile sits next to its two parts and to all members. |
| Perspective switching | The sidebar switches between the six trees. Each tree keeps its own open cluster, cut and comparison when the user comes back to it. |
| Cross-perspective cluster comparison tools | *Compare with* shows the open cluster by the segments of another perspective, or by plan, account type, age band, country or industry, as bars against all members with a table of ratios. The clusters of the cut are shown against the same groups in a heatmap, with their agreement (ARI). |

Switching trees does not carry a group of members from one tree to another: each tree opens its own clusters. To follow the members of a cluster into another perspective, *Compare with* shows their composition. It uses the notebook's segments of the other perspective, not a cut of its tree.

The guidelines' example perspectives map onto ours:

* **Behavioral:** the behavior perspective.
* **Temporal:** the exploratory temporal tree, built on tenure and the days without a visit. The value perspective also uses tenure, next to spend.
* **Demographic:** the exploratory demographic tree, built on age band and country.

The two exploratory trees build none of the segments. The clustering notebook uses no demographic variable in any distance (its Section 8), and its value and behavior perspectives already contain tenure and the days without a visit. The two trees show how the members group on these variables alone, and how those groups relate to the segments.

## How the trees are built

| Perspective | Leaves | Merging | Cut shown first |
|---|---|---|---|
| Value | 16: four sub-groups of each value segment (K-means inside the segment, fitted on the members with recorded revenue) | Ward, weighted by the fitted members of each sub-group | 4, the notebook's k (ARI 0.922 with the notebook's K-means segments) |
| Behavior | 24: four sub-groups of each behavior segment | Ward, weighted by size | 6 (ARI 0.878) |
| Services | The 32 combinations of five support services | Average linkage on the Jaccard distance, weighted by members, as in the notebook's Section 15 | 6: exactly the six service profiles |
| Final segments | The 23 value × behavior combinations | Ward weighted by size, in the merge space of the notebook's Section 16 | 6: exactly the six final segments |
| Demographic (exploratory) | The 54 combinations of six age bands and nine countries, each with an *unknown* category (681 members have no age) | Ward on the binary indicators of age band and country, weighted by size | 4: the largest jump in merging height between 3 and 6 clusters |
| Temporal (exploratory) | 16 K-means sub-groups of tenure and the days without a visit (logged), both standardised as in Part A | Ward, weighted by size | 4: the same rule |

In the four notebook trees, every leaf lies inside one segment. A link therefore takes the colour of a segment when all the members below it belong to that segment, and is grey otherwise. An exploratory tree has no segments, so the four groups of its first cut take their place: in the colours, the composition chart and the main group. The colours and their order are those of the notebooks (Okabe–Ito). Hovering over a node shows its size, its main segment or group, and a short profile.

All members of a demographic combination share the same indicators, so Ward on the combinations is Ward on the members themselves, and the largest combinations stay apart until the top. Both exploratory trees are a picture of the base on 2024-01-01, not trajectories. For a membership with a recorded end, the days without a visit are those before the end.

## What it shows

* **Final segments.** The six segments are six pure subtrees.
  * Established high spenders join the Guest hosts first (height 46.4), then the Event organisers (62.8) and Dormant long-standing (73.1).
  * Core desk users and Short-stay light users join at 73.0.
  * The first split of the tree separates 4,818 members of the four higher-spending segments from the 10,182 desk and short-stay members.
* **Behavior.**
  * Long absence and Event organisers each form one pure subtree.
  * The Meeting-room users share a subtree with 202 Regular desk users.
  * Long absence joins most Light users at height 73.4, the 19th of 23 merges.
  * All 1,039 Guest hosts lie in one subtree, together with 356 Regular desk users and 291 Light users.
* **Value.** High spend, long tenure and High spend, short tenure each form one pure subtree. Moderate spend, long tenure is split: 2,653 of its members join High spend, short tenure, and the other 403 join Low spend, short tenure.
* **Demographic (exploratory).** The tree first separates the Portuguese members aged 25–34 (3,818), then those aged 35–44 (3,592). The two other groups are the members of other countries, mostly aged 25–44 (3,615), and the remaining ages (3,975). The four groups have almost the same mix of final segments (ARI 0.007): the segments do not follow demographic groups.
* **Temporal (exploratory).** The first cut has four groups:
  * short memberships with few recent visits (median tenure 2 months, 40 days without a visit): 4,891 members, mostly Short-stay light users;
  * members of about 7 months who visit (3 days): 3,909, mostly Core desk users;
  * long-standing members who visit (22 months, 5 days): 4,660;
  * long-standing members who stay away (26 months, 190 days): 1,540.

  The last group holds all 1,415 Dormant long-standing members, found here without spend or any other behavior input. Of its members, 95% are apparently open; this is no independent check, because the days without a visit depend on the status. The four groups agree with the final segments at ARI 0.527.
* **Comparison.** The six final segments agree with the behavior segments at ARI 0.713, with the value segments at 0.344 and with the plan at 0.158. With country the ARI is 0.061, and with age band, account type or industry it is at most 0.009: the segments barely overlap with demographic groups. An ARI near zero means that two partitions barely agree. Single segments can still differ in composition, which *Compare with* shows.

## Why this bonus, and what it adds

The notebook draws two of these trees as static figures (Sections 15 and 16) and shows the value and behavior segments only as partitions. The app turns the multi-perspective logic of the segmentation (Lab 10) into something a reader can explore:

* open any branch and see who is in it;
* follow one cluster into another perspective;
* check how the segments relate to variables that were never used to build them, and how the members group on those variables alone.

## Challenges

* **Too many members for a readable tree.** The leaves are groups (sub-groups, combinations or patterns), never single members.
* **The value and behavior trees depend on how finely the segments are split first.** With 4, 6, 8 and 12 sub-groups per segment, the cut at the notebook's k agrees with the K-means segments at ARI 0.922, 0.589, 0.723 and 0.576 for value, and at 0.878, 0.802, 0.659 and 0.616 for behavior. We kept four sub-groups, which keeps the trees readable, and the app states this sensitivity next to the agreement. The test varies how the leaves are built; it does not show that these perspectives lack a hierarchy.
* **A weighting error, found by the independent review.** In the first version, the first leaf of the value and behavior trees was also given the members of the segments not yet split (a weight of 10,511 instead of 834 in the value tree). Its centre moved, and the trees agreed with the notebook at only ARI 0.638 and 0.721. A test now checks the weight and the centre of every leaf on a small example computed by hand.
* **Clicks.** Streamlit returns a click on a Plotly chart as a selection. A callback opens the clicked node before the page is drawn again. The buttons and the picker do the same without a mouse, and the tests use them.
* **Widget state.** Streamlit forgets the value of a widget that is not drawn, so each perspective keeps its own copy of its cut and comparison. The picker of the cut is cleared after use, so it never shows a cluster that is no longer open.
* **Faithfulness to the notebook.** The tests check that:
  * the services and final trees reproduce the notebook's six profiles and six segments exactly;
  * every leaf of the four notebook trees lies in one segment, and every demographic leaf in one combination;
  * every cut from 2 to 12 divides the 15,000 members into the requested number of clusters;
  * each perspective keeps its cut and comparison when the user switches trees and comes back.

## Video script (target 4 min 35 s, at most 5 minutes)

To be recorded by the group with the app running locally and already loaded.

| Time | Show | Say |
|---|---|---|
| 0:00–0:20 | The app on the Value tree. | What the app is: six interactive trees, four from the clustering notebook and two exploratory, built from the notebook's files, with nothing leaving the computer. The leaves are groups of members. |
| 0:20–1:10 | Switch to *Final segments*, hover over a few nodes and point at the dashed cut. | The six coloured subtrees are the six final segments (ARI 1.000). Established high spenders and Guest hosts merge first (46.4), then the Event organisers join (62.8). Core desk users and Short-stay light users join at 73.0, just before Dormant long-standing joins the other branch (73.1). The first split separates 4,818 members from 10,182. |
| 1:10–2:05 | Click the Dormant long-standing node. Show the cards, the composition and the profile. Open the upper part, go up to the parent, open the lower part, go up again. | Cluster detail expansion: 1,415 members, 1,373 apparently open, a median of 193 days without a visit, and the two parts side by side. |
| 2:05–3:10 | Switch to *Behavior*, *Services*, *Temporal (exploratory)* and *Demographic (exploratory)*. Move the cut slider once. | Perspective switching. In Behavior, Long absence and Event organisers are pure subtrees. In Services, the six profiles, with *No support service* joining last. The temporal tree, built on tenure and days without a visit only, finds a group of 1,540 that holds all 1,415 Dormant long-standing members. The demographic groups have almost the same segment mix (ARI 0.007). |
| 3:10–4:15 | Back to *Final segments*, open the Dormant node again. Set *Compare with* to Value, then Plan, then Age band. | Cross-perspective tools. Dormant long-standing is 57.5% High spend, long tenure. Full-time and dedicated-desk plans are over-represented (ratios 2.49 and 3.24), and hot desk is almost absent (2 of 1,415 members). By age band, the whole cut agrees at ARI 0.003: the segments do not follow age. |
| 4:15–4:35 | *Back to the whole tree*. | The limits (the value and behavior trees depend on the number of sub-groups; the exploratory trees build no segment), what the app adds to the report, and how the tests keep it faithful to the notebook. |
