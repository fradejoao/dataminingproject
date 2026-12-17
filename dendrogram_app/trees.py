"""Hierarchical trees of the four perspectives of the clustering notebook, and of two exploratory ones (demographic and
temporal), built from the files that Group21_Clustering_Code.ipynb writes.

Nothing here uses Streamlit, so the trees can be tested on their own (tests/test_dendrogram.py).
"""

from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from scipy.cluster.hierarchy import dendrogram as scipy_dendrogram
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score

ROOT = Path(__file__).resolve().parents[1]
DATA_ZIP = ROOT / "data/processed/preclustering/Group21_PreClustering_Data.zip"
SEGMENTS_CSV = ROOT / "data/processed/clustering/Group21_Segments.csv"
RANDOM_STATE = 21                      # the seed of the clustering notebook

VALUE_SEGMENTS = ["High spend, long tenure", "High spend, short tenure", "Moderate spend, long tenure", "Low spend, short tenure"]
BEHAVIOR_SEGMENTS = ["Regular desk users", "Meeting-room users", "Guest hosts", "Event organisers", "Light users", "Long absence"]
SERVICE_PROFILES = ["No support service", "Print only", "Mail handling, no storage", "Phone booths", "Day passes", "Storage"]
FINAL_SEGMENTS = ["Core desk users", "Short-stay light users", "Established high spenders", "Dormant long-standing",
                  "Guest hosts", "Event organisers"]
PERSPECTIVES = {   # perspective: (column of the segment file, segments in colour order)
    "Value": ("value segment", VALUE_SEGMENTS),
    "Behavior": ("behavior segment", BEHAVIOR_SEGMENTS),
    "Services": ("service profile", SERVICE_PROFILES),
    "Final segments": ("final segment", FINAL_SEGMENTS),
}
NOTEBOOK_K = {"Value": 4, "Behavior": 6, "Services": 6, "Final segments": 6}
EXPLORATORY = ["Demographic", "Temporal"]      # two more trees, for exploration only: they build none of the segments
SEGMENT_NOUN = {"Value": "value segments", "Behavior": "behavior segments", "Services": "service profiles",
                "Final segments": "final segments", "Demographic": "demographic groups", "Temporal": "temporal groups"}
CATEGORY_COLORS = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#CC79A7", "#56B4E9"]   # Okabe–Ito, as in the notebooks
MIXED, INK, BAND = "#666666", "#202020", "#EDEDED"
SERVICE_SHORT = {"uses_print": "print", "uses_mail_handling": "mail", "uses_phone_booths": "phone booths",
                 "uses_day_passes": "day passes", "uses_storage": "storage"}
PLAN_NAMES = {"hot_desk": "Hot desk", "flex": "Flex", "full_time": "Full time", "dedicated_desk": "Dedicated desk",
              "private_office": "Private office", "unknown": "Unknown"}
LENSES = list(PERSPECTIVES) + ["Plan", "Account type", "Age band", "Country", "Industry"]
AGE_BANDS = ["under 25", "25-34", "35-44", "45-54", "55 and over", "unknown"]


def data_ready():
    return DATA_ZIP.is_file() and SEGMENTS_CSV.is_file()


def load_data(zip_path=DATA_ZIP, segments_path=SEGMENTS_CSV):
    # The standardised matrices of Part A, the member table and the segments of every member.
    with ZipFile(zip_path) as archive:
        data = {name: pd.read_csv(archive.open(f"{file}.csv"), index_col="member_id")
                for name, file in [("value", "matrix_value"), ("behavior", "matrix_behavior_with_inactivity"),
                                   ("services", "matrix_services"), ("members", "member_table")]}
    data["segments"] = pd.read_csv(segments_path, index_col="member_id")
    for name, table in data.items():
        if not table.index.equals(data["segments"].index):
            raise ValueError(f"The {name} table and the segment file list different members: run the clustering notebook again.")
    for column, names in PERSPECTIVES.values():
        if not data["segments"][column].isin(names).all():
            raise ValueError(f"Unexpected values in '{column}': run the clustering notebook again.")
    return data


@dataclass
class Tree:
    perspective: str
    merges: np.ndarray            # SciPy linkage format: child, child, height, leaves below
    leaf_of_member: np.ndarray    # the leaf of every member
    leaf_names: list
    leaf_segment: np.ndarray      # the segment of each leaf (every leaf lies in one segment, or in one group of a first cut)
    height_name: str
    leaf_kind: str
    segment_names: list = None    # the notebook's segments, or the groups of an exploratory tree's first cut
    default_k: int = None         # the cut shown first: the notebook's k, or an exploratory tree's first cut

    def __post_init__(self):
        if self.segment_names is None:
            self.segment_names = PERSPECTIVES[self.perspective][1]
        if self.default_k is None:
            self.default_k = NOTEBOOK_K[self.perspective]
        n = len(self.leaf_names)
        self.leaves_under = {i: [i] for i in range(n)}
        self.children, self.parent = {}, {}
        for step, (a, b, _, _) in enumerate(self.merges):
            a, b, node = int(a), int(b), n + step
            self.leaves_under[node] = self.leaves_under[a] + self.leaves_under[b]
            self.children[node] = (a, b)
            self.parent[a] = self.parent[b] = node
        self.root = 2 * n - 2
        self.leaf_size = np.bincount(self.leaf_of_member, minlength=n)
        self.order = scipy_dendrogram(self.merges, no_plot=True)["leaves"]       # leaves from top to bottom
        self.position = {leaf: 5 + 10 * i for i, leaf in enumerate(self.order)}
        for step, (a, b, _, _) in enumerate(self.merges):
            self.position[n + step] = (self.position[int(a)] + self.position[int(b)]) / 2

    @property
    def n_leaves(self):
        return len(self.leaf_names)

    @property
    def exploratory(self):
        return self.perspective in EXPLORATORY

    def height(self, node):
        return 0.0 if node < self.n_leaves else float(self.merges[node - self.n_leaves, 2])

    def members(self, node):
        # Boolean mask of the members below a node.
        return np.isin(self.leaf_of_member, self.leaves_under[node])

    def size(self, node):
        return int(self.leaf_size[self.leaves_under[node]].sum())

    def segment_counts(self, node):
        return np.bincount(self.leaf_segment[self.leaves_under[node]], weights=self.leaf_size[self.leaves_under[node]],
                           minlength=len(self.segment_names))

    def colour(self, node):
        # A node takes the colour of its segment when all its leaves share one; otherwise it is grey.
        segments = set(self.leaf_segment[self.leaves_under[node]])
        return CATEGORY_COLORS[segments.pop()] if len(segments) == 1 else MIXED

    def cut(self, k):
        # The k nodes that remain when the last k - 1 merges are undone, from top to bottom of the plot.
        nodes = {self.root}
        while len(nodes) < k:
            latest = max(node for node in nodes if node >= self.n_leaves)
            nodes.remove(latest)
            nodes.update(self.children[latest])
        return sorted(nodes, key=lambda node: self.position[node])

    def cut_labels(self, k):
        labels = np.empty(len(self.leaf_of_member), int)
        for c, node in enumerate(self.cut(k)):
            labels[self.members(node)] = c
        return labels

    def cut_height(self, k):
        return (self.merges[-k, 2] + self.merges[-k + 1, 2]) / 2

    def describe(self, node):
        counts = self.segment_counts(node)
        top = counts.argmax()
        names = self.segment_names
        kind = self.leaf_kind if node < self.n_leaves else "cluster"
        return f"{kind} {node}: {self.size(node):,} members, {100 * counts[top] / counts.sum():.0f}% {names[top]}"


def weighted_ward(centroids, sizes):
    # Ward's criterion on group centroids weighted by group size (as in Section 16.1 of the clustering notebook).
    groups = {i: ([i], float(sizes[i]), centroids[i].astype(float)) for i in range(len(sizes))}
    scipy_id = {i: i for i in range(len(sizes))}
    merges = []
    while len(groups) > 1:
        keys = list(groups)
        cost, a, b = min((groups[a][1] * groups[b][1] / (groups[a][1] + groups[b][1]) * ((groups[a][2] - groups[b][2]) ** 2).sum(), a, b)
                         for i, a in enumerate(keys) for b in keys[i + 1:])
        members_a, n_a, c_a = groups[a]
        members_b, n_b, c_b = groups.pop(b)
        merges.append([scipy_id[a], scipy_id[b], np.sqrt(2 * cost), len(members_a) + len(members_b)])
        groups[a] = (members_a + members_b, n_a + n_b, (n_a * c_a + n_b * c_b) / (n_a + n_b))
        scipy_id[a] = len(sizes) + len(merges) - 1
    return np.array(merges)


def average_linkage(distance, counts):
    # Average linkage on all members, computed on the distinct patterns (Section 15.1 of the clustering notebook).
    groups = {i: [i] for i in range(len(counts))}
    scipy_id = {i: i for i in range(len(counts))}
    merges = []
    while len(groups) > 1:
        keys = list(groups)
        d, a, b = min(((counts[groups[a]][:, None] * counts[groups[b]][None, :] * distance[np.ix_(groups[a], groups[b])]).sum()
                       / (counts[groups[a]].sum() * counts[groups[b]].sum()), a, b) for i, a in enumerate(keys) for b in keys[i + 1:])
        merges.append([scipy_id[a], scipy_id[b], d, len(groups[a]) + len(groups[b])])
        groups[a] = groups[a] + groups.pop(b)
        scipy_id[a] = len(counts) + len(merges) - 1
    return np.array(merges, float)


def nested_leaves(X, segment, fit_rows, per_segment):
    # K-means inside each notebook segment, so that every leaf lies in one segment; centres and sizes use the fitted rows.
    leaf = np.zeros(len(X), int)
    centres, sizes, leaf_segment = [], [], []
    for g in range(segment.max() + 1):
        rows, offset = segment == g, len(sizes)
        model = KMeans(per_segment, n_init=10, random_state=RANDOM_STATE).fit(X[rows & fit_rows])
        leaf[rows] = offset + model.predict(X[rows])
        for j in range(per_segment):
            fitted = rows & fit_rows & (leaf == offset + j)
            centres.append(X[fitted].mean(axis=0))
            sizes.append(int(fitted.sum()))
            leaf_segment.append(g)
    return leaf, np.array(centres), np.array(sizes), np.array(leaf_segment)


def segment_codes(data, perspective):
    column, names = PERSPECTIVES[perspective]
    return data["segments"][column].map(names.index).to_numpy()


def value_tree(data, per_segment=4):
    # Value is fitted on the members with recorded revenue, as in the notebook; the others join the nearest leaf of their segment.
    reference = data["segments"]["value reference"].eq(True).to_numpy()
    segment = segment_codes(data, "Value")
    leaf, centres, sizes, leaf_segment = nested_leaves(data["value"].to_numpy(), segment, reference, per_segment)
    names = [f"{VALUE_SEGMENTS[g]} · {j + 1}" for g in range(len(VALUE_SEGMENTS)) for j in range(per_segment)]
    return Tree("Value", weighted_ward(centres, sizes), leaf, names, leaf_segment,
                "Ward merging height (standardised log revenue and tenure)", "leaf")


def behavior_tree(data, per_segment=4):
    segment = segment_codes(data, "Behavior")
    everyone = np.ones(len(segment), bool)
    leaf, centres, sizes, leaf_segment = nested_leaves(data["behavior"].to_numpy(), segment, everyone, per_segment)
    names = [f"{BEHAVIOR_SEGMENTS[g]} · {j + 1}" for g in range(len(BEHAVIOR_SEGMENTS)) for j in range(per_segment)]
    return Tree("Behavior", weighted_ward(centres, sizes), leaf, names, leaf_segment,
                "Ward merging height (five standardised behavior inputs)", "leaf")


def services_tree(data):
    # The 32 combinations of the five support services, Jaccard distance and average linkage weighted by members.
    flags = data["services"].to_numpy().astype(bool)
    patterns, leaf, counts = np.unique(flags, axis=0, return_inverse=True, return_counts=True)
    leaf = leaf.ravel()
    jaccard = squareform(pdist(patterns, "jaccard"))
    empty = ~patterns.any(axis=1)
    jaccard[np.ix_(empty, empty)] = 0.0                                   # no service at all: alike
    jaccard[np.ix_(empty, ~empty)] = jaccard[np.ix_(~empty, empty)] = 1.0
    profile = segment_codes(data, "Services")
    leaf_segment = np.array([np.bincount(profile[leaf == i]).argmax() for i in range(len(patterns))])
    names = [" + ".join(SERVICE_SHORT[s] for s, used in zip(data["services"].columns, p) if used) or "none of the five"
             for p in patterns]
    return Tree("Services", average_linkage(jaccard, counts), leaf, names, leaf_segment,
                "Average Jaccard distance between the merged groups", "pattern")


def final_tree(data):
    # The value x behavior combinations merged by weighted Ward in the space of Section 16 (reference members).
    segments = data["segments"]
    reference = segments["value reference"].eq(True).to_numpy()
    value, behavior = data["value"].to_numpy(), data["behavior"].to_numpy()
    blocks = np.hstack([value / np.sqrt(value[reference].var(axis=0).sum()), behavior / np.sqrt(behavior[reference].var(axis=0).sum())])
    combination = pd.Series(list(zip(segment_codes(data, "Value"), segment_codes(data, "Behavior"))), index=segments.index)
    centroids = pd.DataFrame(blocks[reference]).groupby(combination[reference].to_numpy()).mean()
    sizes = combination[reference].value_counts().reindex(centroids.index).to_numpy()
    leaf = combination.map({c: i for i, c in enumerate(centroids.index)}).to_numpy()
    final = segment_codes(data, "Final segments")
    leaf_segment = np.array([np.bincount(final[leaf == i]).argmax() for i in range(len(centroids))])
    names = [f"{VALUE_SEGMENTS[v]} × {BEHAVIOR_SEGMENTS[b]}" for v, b in centroids.index]
    return Tree("Final segments", weighted_ward(centroids.to_numpy(), sizes), leaf, names, leaf_segment,
                "Ward merging height (value and behavior blocks, equally weighted)", "combination")


def first_cut(merges):
    # The first cut of an exploratory tree: where the merging height jumps most, among three to six clusters (six colours).
    heights = merges[:, 2]
    return max(range(3, 7), key=lambda k: heights[-k + 1] - heights[-k])


def exploratory_tree(perspective, merges, leaf, names, height_name, leaf_kind, name_group):
    # An exploratory tree has no segments: the groups of its first cut take their place (colours, composition, main group).
    tree = Tree(perspective, merges, leaf, names, np.zeros(len(names), int), height_name, leaf_kind,
                segment_names=[], default_k=first_cut(merges))
    groups = tree.cut(tree.default_k)
    for g, node in enumerate(groups):
        tree.leaf_segment[tree.leaves_under[node]] = g
    tree.segment_names = [name_group(tree.members(node)) for node in groups]
    return tree


def demographic_tree(data):
    # Exploratory. The age band x country combinations (unknown kept as a category), as binary indicators, merged by Ward
    # weighted by size. All members of a combination have the same indicators, so this is Ward on the members themselves.
    age, _ = lens_labels(data, "Age band")
    country, _ = lens_labels(data, "Country")
    combination = (age + " · " + country).to_numpy()
    indicators = pd.get_dummies(pd.DataFrame({"age": age, "country": country})).astype(float)
    centroids = indicators.groupby(combination).mean()
    sizes = pd.Series(combination).value_counts().reindex(centroids.index).to_numpy()
    leaf = pd.Series(combination).map({c: i for i, c in enumerate(centroids.index)}).to_numpy()

    def name_group(rows):
        # Where the group's members live, and the age bands with at least 5% of them ("mainly" when others are left out).
        shares = age[rows].value_counts(normalize=True)
        main = [band for band in AGE_BANDS if shares.get(band, 0) >= 0.05]
        places = set(country[rows])
        where = "Portugal" if places == {"Portugal"} else "outside Portugal" if "Portugal" not in places else "Portugal and others"
        bands = ", ".join(main).replace("unknown", "unknown age")
        return f"{where} · {'mainly ' if shares[main].sum() < 1 - 1e-9 else ''}{bands}"

    return exploratory_tree("Demographic", weighted_ward(centroids.to_numpy(), sizes), leaf, list(centroids.index),
                            "Ward merging height (age band and country indicators)", "combination", name_group)


def temporal_tree(data, n_leaves=16):
    # Exploratory. Tenure and the days without a visit (logged), as standardised in Part A. K-means splits the members into
    # 16 sub-groups, as many leaves as the value tree (two inputs too), merged by Ward weighted by size.
    members = data["members"]
    X = np.column_stack([data["value"]["tenure_months"], data["behavior"]["log_inactivity_days"]])
    leaf = KMeans(n_leaves, n_init=10, random_state=RANDOM_STATE).fit(X).labels_
    sizes = np.bincount(leaf, minlength=n_leaves)
    centres = np.array([X[leaf == j].mean(axis=0) for j in range(n_leaves)])

    def medians(rows):
        return members.loc[rows, "tenure_months"].median(), members.loc[rows, "inactivity_days"].median()

    def name_group(rows):
        tenure, days = medians(rows)
        return f"tenure {tenure:.0f} months · {days:.0f} days without a visit"

    names = [f"{tenure:.1f} months · {days:.0f} day{'' if round(days) == 1 else 's'}"
             for tenure, days in (medians(leaf == j) for j in range(n_leaves))]
    return exploratory_tree("Temporal", weighted_ward(centres, sizes), leaf, names,
                            "Ward merging height (standardised tenure and log days without a visit)", "sub-group", name_group)


def build_trees(data):
    return {"Value": value_tree(data), "Behavior": behavior_tree(data), "Services": services_tree(data),
            "Final segments": final_tree(data), "Demographic": demographic_tree(data), "Temporal": temporal_tree(data)}


def granularity_agreement(data, perspective, sub_groups=(4, 6, 8, 12)):
    # The agreement (ARI) of the cut at the notebook's k with the notebook's segments, for several numbers of sub-groups.
    builder = {"Value": value_tree, "Behavior": behavior_tree}[perspective]
    codes = segment_codes(data, perspective)
    return {n: adjusted_rand_score(codes, builder(data, n).cut_labels(NOTEBOOK_K[perspective])) for n in sub_groups}


def node_details(data, tree):
    # A short profile of every node for its hover text: medians in the inputs' own units, or service use in %.
    members, services = data["members"], data["services"]
    reference = data["segments"]["value reference"].eq(True).to_numpy()
    details = {}
    for node in tree.leaves_under:
        rows = tree.members(node)
        part = members.loc[rows]
        revenue = members.loc[rows & reference, "monthly_revenue"].median()
        prefix = "medians: "
        if tree.perspective == "Services":
            text, prefix = " · ".join(f"{short} {100 * services.loc[rows, column].mean():.0f}%" for column, short in SERVICE_SHORT.items()), ""
        elif tree.perspective == "Demographic":
            age, countries = part["age"].median(), part["country"].astype(str).str.title().value_counts(normalize=True)
            text, prefix = (f"median age {age:.0f}" if pd.notna(age) else "age unknown") + \
                f" · {countries.index[0]} {100 * countries.iloc[0]:.0f}% · team accounts {100 * part['is_team_account'].mean():.0f}%", ""
        elif tree.perspective == "Temporal":
            text = f"{part['tenure_months'].median():.1f} months · {part['inactivity_days'].median():.0f} days without a visit"
        elif tree.perspective == "Behavior":
            text = (f"utilization {part['utilization_rate'].median():.2f} · meeting {part['meeting_hours_per_month'].median():.1f} h · "
                    f"events {part['event_hours_per_month'].median():.1f} h · guests {part['guest_passes_per_month'].median():.1f} · "
                    f"{part['inactivity_days'].median():.0f} days since last visit")
        else:
            text = f"€{revenue:,.0f}/month · {part['tenure_months'].median():.1f} months"
            if tree.perspective == "Final segments":
                text += f" · utilization {part['utilization_rate'].median():.2f} · {part['inactivity_days'].median():.0f} days since last visit"
        details[node] = f"{tree.describe(node)}<br>{prefix}{text}"
    return details


def tree_figure(tree, selected, k, details=None):
    # Horizontal dendrogram: leaves on the left, merges to the right; every node is a clickable marker.
    fig = go.Figure()
    names = tree.segment_names
    leaves = tree.leaves_under[selected]
    spots = [tree.position[leaf] for leaf in leaves]
    fig.add_shape(type="rect", x0=0, x1=max(tree.height(selected), tree.merges[0, 2] * 0.15), y0=min(spots) - 5, y1=max(spots) + 5,
                  fillcolor=BAND, line_width=0, layer="below")
    paths = {}
    for node, (a, b) in tree.children.items():
        h, ya, yb = tree.height(node), tree.position[a], tree.position[b]
        path = paths.setdefault(tree.colour(node), ([], []))
        path[0].extend([tree.height(a), h, h, tree.height(b), None])
        path[1].extend([ya, ya, yb, yb, None])
    for colour in CATEGORY_COLORS[:len(names)] + [MIXED]:
        if colour in paths or colour != MIXED:          # a segment that is a single leaf has no link but keeps its legend entry
            label = names[CATEGORY_COLORS.index(colour)] if colour != MIXED else \
                f"mixed (several {'groups' if tree.exploratory else 'segments'})"
            x, y = paths.get(colour, ([None], [None]))
            fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color=colour, width=2), name=label, hoverinfo="skip"))
    nodes = list(range(tree.n_leaves)) + list(tree.children)
    fig.add_trace(go.Scatter(
        x=[tree.height(node) for node in nodes], y=[tree.position[node] for node in nodes], mode="markers",
        marker=dict(size=[16 if node == selected else (9 if node < tree.n_leaves else 8) for node in nodes],
                    symbol=["square" if node < tree.n_leaves else "circle" for node in nodes],
                    color=[tree.colour(node) for node in nodes],
                    line=dict(color=[INK if node == selected else "white" for node in nodes],
                              width=[3 if node == selected else 1 for node in nodes])),
        customdata=[[node] for node in nodes], hoverinfo="text",
        hovertext=[(details or {}).get(node, tree.describe(node)) for node in nodes],
        showlegend=False, unselected=dict(marker=dict(opacity=1)), name="nodes"))
    fig.add_vline(x=tree.cut_height(k), line=dict(color=INK, dash="dash", width=1.2),
                  annotation_text=f"cut: {k} clusters", annotation_position="top right", annotation_yanchor="top")
    fig.update_yaxes(tickvals=[tree.position[leaf] for leaf in tree.order],
                     ticktext=[f"{tree.leaf_names[leaf]} ({tree.leaf_size[leaf]:,})" for leaf in tree.order],
                     autorange="reversed", showgrid=False, zeroline=False, tickfont=dict(size=11))
    fig.update_xaxes(title=tree.height_name, showgrid=False, zeroline=False, rangemode="tozero")
    fig.update_layout(height=140 + 24 * tree.n_leaves, margin=dict(l=10, r=10, t=40, b=50), plot_bgcolor="white",
                      paper_bgcolor="white", font=dict(color=INK), clickmode="event+select", dragmode=False,
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text="Link colour: "),
                      hoverlabel=dict(bgcolor="white"))
    return fig


def lens_labels(data, lens):
    # Labels of every member in a perspective's segments or in a descriptive variable, with the order to show them in.
    members = data["members"]
    if lens in PERSPECTIVES:
        column, names = PERSPECTIVES[lens]
        return data["segments"][column], names
    if lens == "Plan":
        return members["plan_tier"].map(PLAN_NAMES), list(PLAN_NAMES.values())
    if lens == "Account type":
        return members["is_team_account"].map({True: "Team account", False: "Individual"}), ["Individual", "Team account"]
    if lens == "Age band":
        age = pd.cut(members["age"], [0, 25, 35, 45, 55, np.inf], right=False, labels=AGE_BANDS[:-1]).astype(object).fillna("unknown")
        return age, AGE_BANDS
    column = {"Country": "country", "Industry": "industry"}[lens]
    labels = members[column].astype(str).str.title()
    return labels, list(labels.value_counts().index)


def profile_table(data, masks):
    # Several groups of members side by side (name: boolean mask): medians in the inputs' own units and shares in %.
    members, segments, services = data["members"], data["segments"], data["services"]
    reference = segments["value reference"].eq(True).to_numpy()

    def summary(rows):
        part = members.loc[rows]
        row = {"members": f"{rows.sum():,}",
               "apparently open on 2024-01-01 (%)": f"{100 * segments.loc[rows, 'apparently open on 2024-01-01'].eq(True).mean():.0f}",
               "median recorded €/month": f"{members.loc[rows & reference, 'monthly_revenue'].median():,.0f}" if (rows & reference).any() else "–",
               "median tenure (months)": f"{part['tenure_months'].median():.1f}",
               "median utilization": f"{part['utilization_rate'].median():.2f}",
               "median meeting-room hours/month": f"{part['meeting_hours_per_month'].median():.1f}",
               "median event-space hours/month": f"{part['event_hours_per_month'].median():.1f}",
               "median guest passes/month": f"{part['guest_passes_per_month'].median():.1f}",
               "median days since last visit": f"{part['inactivity_days'].median():.0f}"}
        for column, short in SERVICE_SHORT.items():
            row[f"uses {short} (%)"] = f"{100 * services.loc[rows, column].mean():.0f}"
        row["team accounts (%)"] = f"{100 * part['is_team_account'].mean():.0f}"
        row["median age"] = f"{part['age'].median():.0f}"
        plans = part["plan_tier"].map(PLAN_NAMES).value_counts(normalize=True)
        row["main plan"] = f"{plans.index[0]} ({100 * plans.iloc[0]:.0f}%)"
        return row

    return pd.DataFrame({name: summary(mask) for name, mask in masks.items()})
