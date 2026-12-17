"""Run from the repository with: python -m streamlit run dendrogram_app/app.py."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import adjusted_rand_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dendrogram_app.trees import (
    CATEGORY_COLORS, DATA_ZIP, EXPLORATORY, INK, LENSES, NOTEBOOK_K, PERSPECTIVES, ROOT, SEGMENT_NOUN, SEGMENTS_CSV,
    build_trees, data_ready, granularity_agreement, lens_labels, load_data, node_details, profile_table, segment_codes, tree_figure,
)

st.set_page_config(page_title="ACDC · Multi-view Dendrogram", layout="wide")
st.title("ACDC Multi-view Dendrogram")
st.caption("Group 21 · Navigate the hierarchical clustering of the members in four perspectives of the clustering notebook "
           "and two exploratory ones, and compare the perspectives")

ABOUT = {
    "Value": "How much members bring and for how long: log monthly revenue and tenure. Each of the four value segments is split "
             "into four sub-groups (K-means inside the segment), and the 16 sub-groups are merged by Ward.",
    "Behavior": "How members use the space: utilization, meeting-room, event-space and guest-pass intensity, and the days since "
                "the last visit. Each of the six behavior segments is split into four sub-groups, merged by Ward.",
    "Services": "Which support services members rely on: the 32 combinations of five services, merged by average linkage on "
                "the Jaccard distance, as in the clustering notebook (Section 15).",
    "Final segments": "The value × behavior combinations, merged by size-weighted Ward with value and behavior weighted equally, "
                      "as in the clustering notebook (Section 16).",
    "Demographic": "Exploratory: it builds none of the segments. The 54 combinations of age band and country, as binary "
                   "indicators, merged by size-weighted Ward. Unknown age (681 members) and unknown country are categories of their "
                   "own. Every member of a combination has the same indicators, so the largest combinations stay apart until the top.",
    "Temporal": "Exploratory: it builds none of the segments. Tenure and the days without a visit (logged), standardised as in "
                "Part A; K-means splits the members into 16 sub-groups, merged by size-weighted Ward. A picture on 2024-01-01, "
                "not a trajectory: for a membership with a recorded end, the days without a visit are those before the end.",
}


@st.cache_data(show_spinner="Building the six trees…")
def read_trees(zip_modified_ns, csv_modified_ns):
    # The modification times are part of the cache key, so a new run of the notebook rebuilds the trees.
    data = load_data()
    trees = build_trees(data)
    granularity = {name: granularity_agreement(data, name) for name in ("Value", "Behavior")}
    return data, trees, {name: node_details(data, tree) for name, tree in trees.items()}, granularity


def go_to(perspective, node):
    st.session_state[f"node_{perspective}"] = node


def take_click(perspective):
    # A click on a node of the tree opens it.
    points = st.session_state[f"tree_{perspective}"].selection.points
    if points:
        custom = points[0].get("customdata")
        node = custom[0] if isinstance(custom, (list, tuple)) else custom
        if node is not None:
            go_to(perspective, int(node))


def pick_cluster(perspective, key):
    if st.session_state[key] is not None:
        go_to(perspective, st.session_state[key])
        st.session_state[key] = None          # cleared, so that the picker never shows a cluster that is no longer open


if not data_ready():
    st.info("Run Group21_Clustering_Code.ipynb first: it writes the two files this app reads.")
    st.markdown(f"Expected: `{DATA_ZIP.relative_to(ROOT)}` and `{SEGMENTS_CSV.relative_to(ROOT)}`. See `dendrogram_app/README.md`.")
    st.stop()

try:
    data, trees, details, granularity = read_trees(DATA_ZIP.stat().st_mtime_ns, SEGMENTS_CSV.stat().st_mtime_ns)
except (ValueError, KeyError, OSError) as error:
    st.error(f"The files of the clustering notebook could not be read: {error}")
    st.stop()

st.sidebar.header("Explore a tree")
perspective = st.sidebar.radio("Perspective", list(trees), key="perspective",
                               format_func=lambda name: f"{name} (exploratory)" if name in EXPLORATORY else name)
tree = trees[perspective]
st.sidebar.caption(ABOUT[perspective])
lenses = [name for name in LENSES if name != perspective]
cut_key, lens_key = f"cut_{perspective}", f"lens_{perspective}"
for key, first in ((cut_key, tree.default_k), (lens_key, lenses[0])):
    # Streamlit forgets a widget's value while the widget is not drawn, so each perspective keeps its own copy.
    if key not in st.session_state:
        st.session_state[key] = st.session_state.get(f"kept_{key}", first)
k = st.sidebar.slider("Cut the tree into clusters", 2, 12, key=cut_key)
lens = st.sidebar.selectbox("Compare with", lenses, key=lens_key)
st.session_state[f"kept_{cut_key}"], st.session_state[f"kept_{lens_key}"] = k, lens
st.sidebar.button("Back to the whole tree", on_click=go_to, args=(perspective, tree.root), key="reset")
st.sidebar.caption("Click a node of the tree, or use the buttons under it, to open a cluster. Plan, account type and industry "
                   "build no tree, and age and country build only the exploratory demographic tree: none of them builds the "
                   "segments. Switching trees keeps each tree's open cluster; to follow its members into another perspective, "
                   "use *Compare with*.")

node = st.session_state.get(f"node_{perspective}", tree.root)
if node not in tree.leaves_under:          # a stored node from an older version of the trees
    node = tree.root
names = tree.segment_names

st.subheader(f"{perspective}: {tree.n_leaves} {'leaves' if tree.leaf_kind == 'leaf' else tree.leaf_kind + 's'}, "
             f"{tree.leaf_size.sum():,} members")
if tree.exploratory:
    st.caption(f"Exploratory tree: it builds none of the notebook's segments, so there is no partition of the notebook to compare "
               f"it with. The first cut, {tree.default_k} groups, is where the merging height jumps most between 3 and 6 clusters. "
               "A link takes the colour of a group when all the members below it belong to that group.")
else:
    agreement = adjusted_rand_score(segment_codes(data, perspective), tree.cut_labels(NOTEBOOK_K[perspective]))
    note = ("the same segments" if agreement > 0.9999 else
            "the notebook's segments come from K-means, which draws some borders differently from Ward")
    text = (f"Cut at {NOTEBOOK_K[perspective]} clusters, the tree agrees with the notebook's {SEGMENT_NOUN[perspective]} "
            f"at ARI {agreement:.3f}: {note}.")
    if perspective in granularity:
        other = granularity[perspective]
        text += (f" With 6, 8 or 12 sub-groups per segment instead of 4, this agreement would be {other[6]:.3f}, {other[8]:.3f} "
                 f"and {other[12]:.3f}: the tree depends on how finely each segment is split first.")
    st.caption(text + " A link takes the colour of a segment when all the members below it belong to that segment.")
st.plotly_chart(tree_figure(tree, node, k, details[perspective]), key=f"tree_{perspective}", on_select=lambda: take_click(perspective),
                selection_mode="points", config={"displayModeBar": False}, width="stretch")

# The selected cluster: size, composition, profile and its two parts.
mask = tree.members(node)
open_now = data["segments"]["apparently open on 2024-01-01"].eq(True).to_numpy()
st.subheader(f"Selected {tree.describe(node)}")
cards = st.columns(4)
cards[0].metric("Members", f"{mask.sum():,}")
cards[0].caption(f"{100 * mask.mean():.1f}% of all members")
cards[1].metric("Apparently open on 2024-01-01", f"{(mask & open_now).sum():,}")
cards[1].caption(f"{100 * open_now[mask].mean():.0f}% of the cluster")
cards[2].metric("Merging height", f"{tree.height(node):.2f}")
cards[2].caption(tree.height_name)
counts = tree.segment_counts(node)
cards[3].metric("Main group" if tree.exploratory else "Main segment", f"{100 * counts.max() / counts.sum():.0f}%")
cards[3].caption(f"of the cluster: {names[counts.argmax()]}")

parts = sorted(tree.children.get(node, ()), key=lambda child: tree.position[child])
navigation = st.columns(4)
parent = tree.parent.get(node)
navigation[0].button("Up to the parent", disabled=parent is None, on_click=go_to, args=(perspective, parent), key="go_parent")
for i, child in enumerate(parts):
    navigation[i + 1].button(f"Open the {'upper' if i == 0 else 'lower'} part ({tree.size(child):,})", on_click=go_to,
                             args=(perspective, child), key=f"go_child_{i}")
pick_key = f"pick_{perspective}_{k}"
navigation[3].selectbox("Open a cluster of the cut", tree.cut(k), index=None, key=pick_key, placeholder=f"one of the {k} clusters",
                        format_func=lambda c: f"{tree.describe(c)}", on_change=pick_cluster, args=(perspective, pick_key),
                        label_visibility="collapsed")

left, right = st.columns([2, 3])
with left:
    composition = pd.DataFrame({"segment": names, "members": counts.astype(int),
                                "% of the cluster": 100 * counts / counts.sum()})
    composition_shown = pd.DataFrame({"members": [f"{c:,}" for c in composition["members"]],
                                      "% of the cluster": [f"{p:.1f}" for p in composition["% of the cluster"]]},
                                     index=pd.Index(names, name="group" if tree.exploratory else "segment"))
    chart = go.Figure(go.Bar(y=[name.replace(" · ", "<br>") for name in names], x=composition["% of the cluster"], orientation="h",
                             marker_color=CATEGORY_COLORS[:len(names)], customdata=composition["members"],
                             hovertemplate="%{y}: %{x:.1f}% (%{customdata:,} members)<extra></extra>"))
    chart.update_layout(height=300, margin=dict(t=30, b=40, l=10, r=10), plot_bgcolor="white", paper_bgcolor="white",
                        title=dict(text=f"{SEGMENT_NOUN[perspective].capitalize()} in this cluster", x=0, font=dict(size=14)),
                        font=dict(color=INK))
    chart.update_xaxes(title="% of the cluster's members", range=[0, 100], showgrid=False)
    chart.update_yaxes(autorange="reversed", showgrid=False)
    st.plotly_chart(chart, width="stretch", key="composition_chart")
    st.table(composition_shown)
with right:
    groups = {"this cluster": mask}
    for i, child in enumerate(parts):
        groups[f"{'upper' if i == 0 else 'lower'} part"] = tree.members(child)
    groups["all members"] = np.ones(len(mask), bool)
    st.markdown("**Profile** (medians, or % of members; revenue only where it is recorded)")
    st.dataframe(profile_table(data, groups), width="stretch", height=560)

# Cross-perspective comparison: the selected cluster, and the clusters of the cut, against another perspective or variable.
st.divider()
st.subheader(f"Compare with: {lens}")
labels, order = lens_labels(data, lens)
labels = labels.to_numpy()
left, right = st.columns(2)
with left:
    in_cluster = pd.Series(labels[mask]).value_counts().reindex(order, fill_value=0)
    everyone = pd.Series(labels).value_counts().reindex(order, fill_value=0)
    table = pd.DataFrame({"members of this cluster": in_cluster, "% of this cluster": 100 * in_cluster / in_cluster.sum(),
                          "% of all members": 100 * everyone / everyone.sum()})
    table["ratio"] = table["% of this cluster"] / table["% of all members"]
    colours = CATEGORY_COLORS[:len(order)] if lens in PERSPECTIVES else [CATEGORY_COLORS[0]] * len(order)
    chart = go.Figure()
    chart.add_bar(y=order, x=table["% of this cluster"], orientation="h", marker_color=colours, name="this cluster",
                  customdata=table["members of this cluster"], hovertemplate="%{y}: %{x:.1f}% of this cluster (%{customdata:,} members)<extra></extra>")
    chart.add_scatter(y=order, x=table["% of all members"], mode="markers", name="all members",
                      marker=dict(symbol="diamond", size=11, color=INK, line=dict(color="white", width=1)),
                      hovertemplate="%{y}: %{x:.1f}% of all members<extra></extra>")
    chart.update_layout(height=120 + 34 * len(order), margin=dict(t=60, b=40, l=10, r=10), plot_bgcolor="white", paper_bgcolor="white",
                        title=dict(text=f"The selected cluster by {lens.lower()}", x=0, font=dict(size=14)), font=dict(color=INK),
                        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0))
    chart.update_xaxes(title="% of members", showgrid=False, rangemode="tozero")
    chart.update_yaxes(autorange="reversed", showgrid=False)
    st.plotly_chart(chart, width="stretch", key="lens_node_chart")
    st.table(pd.DataFrame({"members of this cluster": table["members of this cluster"].map("{:,}".format),
                           "% of this cluster": table["% of this cluster"].map("{:.1f}".format),
                           "% of all members": table["% of all members"].map("{:.1f}".format),
                           "ratio": table["ratio"].map("{:.2f}".format)}))
with right:
    cut_nodes = tree.cut(k)
    cut_labels = tree.cut_labels(k)
    crossed = pd.crosstab(cut_labels, labels).reindex(index=range(k), columns=order, fill_value=0)
    row_share = 100 * crossed.div(crossed.sum(axis=1), axis=0)
    rows = [f"{tree.leaf_kind if cut_node < tree.n_leaves else 'cluster'} {cut_node} ({crossed.iloc[c].sum():,})"
            + (" ◀ selected" if cut_node == node else "") for c, cut_node in enumerate(cut_nodes)]
    heat = px.imshow(row_share.to_numpy(), x=[str(name) for name in order], y=rows, color_continuous_scale="Blues", zmin=0, zmax=100,
                     text_auto=".0f", aspect="auto")
    heat.update_traces(customdata=crossed.to_numpy(), hovertemplate="%{y} · %{x}: %{z:.1f}% of the cluster (%{customdata:,} members)<extra></extra>")
    heat.update_layout(height=160 + 40 * k, margin=dict(t=60, b=40, l=10, r=10), paper_bgcolor="white", font=dict(color=INK),
                       title=dict(text=f"The {k} clusters of the cut by {lens.lower()} (% of each cluster)", x=0, font=dict(size=14)),
                       coloraxis_colorbar=dict(title="%"))
    heat.update_xaxes(side="bottom", tickangle=-30)
    st.plotly_chart(heat, width="stretch", key="lens_cut_chart")
    st.caption(f"Agreement between the {k} clusters of the cut (set by the slider) and the {lens.lower()} groups: ARI "
               f"{adjusted_rand_score(cut_labels, labels):.3f} (1 = the same partition, 0 = no more than chance). Unlike the "
               "agreement above the tree, it follows the slider.")

st.divider()
st.caption("Built from the files that Group21_Clustering_Code.ipynb writes. 'Apparently open' is the status recorded for "
           "2024-01-01; medians of revenue use only the members whose revenue was recorded. These are descriptive comparisons: "
           "a cluster's profile does not say why its members behave as they do.")
