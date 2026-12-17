"""Run Group21_Clustering_Code.ipynb first, then: python -m pytest tests/test_dendrogram.py."""

import numpy as np
import pytest
from sklearn.metrics import adjusted_rand_score
from streamlit.testing.v1 import AppTest

from dendrogram_app.trees import (NOTEBOOK_K, PERSPECTIVES, ROOT, build_trees, data_ready, first_cut, granularity_agreement,
                                  lens_labels, load_data, nested_leaves, segment_codes)


@pytest.fixture(scope="module")
def built():
    # The tests that need the notebook's files are skipped when they are missing.
    if not data_ready():
        pytest.skip("Run the clustering notebook to write its files first.")
    data = load_data()
    return data, build_trees(data)


def same_partition(a, b):
    # True when the two labelings group the members in exactly the same way (names aside).
    pairs = set(zip(a, b))
    return len(pairs) == len(set(a)) == len(set(b))


def open_app():
    return AppTest.from_file(str(ROOT / "dendrogram_app/app.py"), default_timeout=120).run()


def test_each_leaf_is_weighted_by_its_own_fitted_members():
    # Two segments with two clear groups each. Member 4 is not fitted (like a member without recorded revenue).
    X = np.array([[0.0], [0.1], [10.0], [10.1], [0.2], [100.0], [100.1], [200.0], [200.1]])
    segment = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1])
    fit_rows = np.array([True, True, True, True, False, True, True, True, True])
    leaf, centres, sizes, leaf_segment = nested_leaves(X, segment, fit_rows, per_segment=2)
    assert leaf[0] == leaf[1] == leaf[4] != leaf[2] == leaf[3]
    assert leaf[5] == leaf[6] != leaf[7] == leaf[8]
    assert list(leaf_segment) == [0, 0, 1, 1]
    assert list(sizes) == [2, 2, 2, 2]
    assert sorted(centres[:2, 0].round(2)) == [0.05, 10.05]
    assert sorted(centres[2:, 0].round(2)) == [100.05, 200.05]


def test_first_cut_is_the_largest_jump_between_three_and_six_clusters():
    # Eight leaves, seven merges. The jump into two clusters (11 to 30) is larger, but the first cut has three to six clusters.
    heights = np.array([1.0, 2.0, 3.0, 4.0, 10.0, 11.0, 30.0])
    merges = np.column_stack([np.zeros(7), np.zeros(7), heights, np.zeros(7)])
    assert first_cut(merges) == 4


def test_trees_cover_every_member(built):
    data, trees = built
    assert {name: tree.n_leaves for name, tree in trees.items()} == {
        "Value": 16, "Behavior": 24, "Services": 32, "Final segments": 23, "Demographic": 54, "Temporal": 16}
    for name, tree in trees.items():
        assert tree.leaf_size.sum() == len(tree.leaf_of_member) == 15000
        assert tree.size(tree.root) == 15000
        assert np.all(np.diff(tree.merges[:, 2]) >= -1e-9)              # no inversions in the tree
        for node, parent in tree.parent.items():
            assert node in tree.children[parent]
        for k in range(2, 13):
            nodes = tree.cut(k)
            assert len(nodes) == k and sum(tree.size(node) for node in nodes) == 15000
            assert np.bincount(tree.cut_labels(k), minlength=k).min() > 0
        if name in PERSPECTIVES:                                         # every leaf lies in one segment of the notebook
            codes = segment_codes(data, name)
            assert all(len(set(codes[tree.leaf_of_member == leaf])) == 1 for leaf in range(tree.n_leaves))


def test_trees_reproduce_the_notebook(built):
    data, trees = built
    for name in ("Services", "Final segments"):
        assert same_partition(trees[name].cut_labels(NOTEBOOK_K[name]), segment_codes(data, name))
    agreement = {name: round(adjusted_rand_score(segment_codes(data, name), trees[name].cut_labels(NOTEBOOK_K[name])), 3)
                 for name in ("Value", "Behavior")}
    assert agreement == {"Value": 0.922, "Behavior": 0.878}
    labels, order = lens_labels(data, "Age band")
    assert set(labels) <= set(order) and labels.eq("unknown").sum() == 681


def test_value_and_behavior_trees_depend_on_the_number_of_sub_groups(built):
    data, _ = built
    assert {n: round(a, 3) for n, a in granularity_agreement(data, "Value").items()} == {4: 0.922, 6: 0.589, 8: 0.723, 12: 0.576}
    assert {n: round(a, 3) for n, a in granularity_agreement(data, "Behavior").items()} == {4: 0.878, 6: 0.802, 8: 0.659, 12: 0.616}


def test_exploratory_trees(built):
    data, trees = built
    demographic, temporal = trees["Demographic"], trees["Temporal"]
    age, _ = lens_labels(data, "Age band")
    country, _ = lens_labels(data, "Country")
    pairs = (age + " | " + country).to_numpy()
    assert all(len(set(pairs[demographic.leaf_of_member == leaf])) == 1 for leaf in range(demographic.n_leaves))
    assert demographic.default_k == temporal.default_k == 4
    assert sorted(demographic.size(node) for node in demographic.cut(4)) == [3592, 3615, 3818, 3975]
    assert sorted(temporal.size(node) for node in temporal.cut(4)) == [1540, 3909, 4660, 4891]
    assert set(demographic.segment_names) == {"Portugal · 25-34", "Portugal · 35-44", "outside Portugal · mainly 25-34, 35-44",
                                              "Portugal and others · mainly under 25, 45-54, unknown age"}
    assert "tenure 26 months · 190 days without a visit" in temporal.segment_names


def test_app_navigation_and_comparison(built):
    _, trees = built
    app = open_app()
    assert not app.exception
    assert app.metric[0].value == "15,000"
    value = trees["Value"]
    upper, lower = sorted(value.children[value.root], key=lambda child: value.position[child])
    app.button(key="go_child_1").click().run()
    assert not app.exception
    assert app.metric[0].value == f"{value.size(lower):,}"
    app.button(key="go_parent").click().run()
    assert app.metric[0].value == "15,000"

    app.radio(key="perspective").set_value("Final segments").run()
    assert not app.exception
    final = trees["Final segments"]
    target = final.cut(6)[0]
    app.selectbox(key="pick_Final segments_6").set_value(target).run()
    assert not app.exception
    assert app.metric[0].value == f"{final.size(target):,}"
    assert app.selectbox(key="pick_Final segments_6").value is None      # cleared, so the same cluster can be picked again
    assert any("ARI 1.000" in caption.value for caption in app.caption)
    for lens in ("Value", "Plan", "Age band", "Country", "Industry", "Account type"):
        app.selectbox(key="lens_Final segments").set_value(lens).run()
        assert not app.exception
    app.slider(key="cut_Final segments").set_value(9).run()
    assert not app.exception
    app.button(key="reset").click().run()
    assert app.metric[0].value == "15,000"
    for name in ("Behavior", "Services", "Demographic", "Temporal"):
        app.radio(key="perspective").set_value(name).run()
        assert not app.exception
        exploratory = name in ("Demographic", "Temporal")
        assert any("agrees with the notebook" in caption.value for caption in app.caption) != exploratory


def test_each_perspective_keeps_its_cut_and_comparison(built):
    app = open_app()
    app.slider(key="cut_Value").set_value(7).run()
    app.selectbox(key="lens_Value").set_value("Plan").run()
    app.radio(key="perspective").set_value("Behavior").run()
    app.radio(key="perspective").set_value("Value").run()
    assert not app.exception
    assert app.slider(key="cut_Value").value == 7
    assert app.selectbox(key="lens_Value").value == "Plan"
