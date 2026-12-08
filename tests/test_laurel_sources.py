import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import laurel_sources as ls  # noqa: E402
import wiki_pack as wp  # noqa: E402

SNAP = Path(__file__).resolve().parent.parent / "snapshot"


def store():
    s = wp.PageStore(SNAP, lambda url: (_ for _ in ()).throw(RuntimeError("offline")))
    s.down = True
    return s


def test_contained_reads_direct_and_bag_notes_and_skips_chances():
    text = """== Contents ==
* {{contains|Bag of Laurels (10 laurels)|chance=guaranteed}} <small>(Contains {{laurel|10}})</small>
* {{contains|Laurel|qty=2|chance=Guaranteed}}
* {{contains|Laurel|chance=chance}}
<!-- * {{contains|Laurel|qty=99}} -->
* {{contains|Tome of Knowledge|chance=guaranteed}}
== Notes ==
* {{contains|Laurel|qty=50}}
"""
    assert ls.contained(text, "Laurel") == 12
    assert ls.contained(text, "Tome of Knowledge") == 1
    assert ls.contained("no contents here", "Laurel") == 0


def test_snapshot_pages_give_the_config_amounts():
    s = store()
    for a in ls.CONFIG["activities"] + ls.CONFIG["containers"]:
        text = s.pages([a["page"]])[a["page"]].text
        for f in a["facts"]:
            assert ls.contained(text, f["item"]) == f["expect"], a["page"]


def _pack():
    nodes = {"currency:3": {"id": "currency:3", "type": "currency", "name": "Laurel", "currency_id": 3,
                            "sources": [{"kind": "other", "inputs": []}]}}
    return {}, nodes


def test_apply_adds_the_weekly_vault_activity_and_the_bag():
    final, nodes = _pack()
    stats, warn = ls.apply(final, nodes, store())
    assert warn == [] and stats == {"activities": 1, "containers": 1, "pages_missing": 0}
    wv = final["wv_weekly"]
    # same id and name as the addon's run-time copy (src/ui/Estimate.cpp AddVault): one activity once merged
    assert wv["name"] == "Wizard's Vault weekly objectives" and wv["max_runs_per_week"] == 1 and wv["mode"] == "pve"
    assert wv["yields"] == [{"node_id": "currency:3", "count": 10}]
    assert "max_runs_per_day" not in wv and wv["_cats"] == []
    srcs = nodes["currency:3"]["sources"]
    assert {"kind": "activity", "inputs": [], "activity_id": "wv_weekly"} in srcs
    assert {"kind": "vendor", "inputs": [{"node_id": "item:68314", "count": 1}], "open_container": True,
            "output_count": 1} in srcs
    assert not any(s["kind"] == "other" for s in srcs)   # the wallet is still read by the addon; "other" only marked "no source"
    bag = nodes["item:68314"]
    # the vault listing is the addon's (AddVault, the account's season limit): the pack never sells the bag itself
    assert bag["sources"] == [{"kind": "other", "inputs": []}]
    assert not any(i["node_id"] == "currency:63" for s in srcs for i in s["inputs"])


def test_apply_is_idempotent_and_keeps_an_existing_activity():
    final, nodes = _pack()
    ls.apply(final, nodes, store())
    before = copy.deepcopy((final, nodes))
    _, warn = ls.apply(final, nodes, store())
    assert (final, nodes) == before
    assert warn == ["laurel sources: activity 'wv_weekly' already in the pack: left as it is"]


def test_no_laurel_node_no_change():
    final, nodes = {}, {}
    assert ls.apply(final, nodes, store()) == ({"activities": 0, "containers": 0, "pages_missing": 0}, [])
    assert final == {} and nodes == {}


def test_page_change_wins_with_a_warning():
    class One:
        def pages(self, titles):
            t = titles[0]
            text = "== Contents ==\n* {{contains|Bag of Laurels (15 laurels)|chance=guaranteed}} {{laurel|15}}\n" \
                if t == "Wizard's Vault Weekly Completion Chest" else "== Contents ==\n* {{contains|Laurel}}\n"
            return {t: wp.Page(t, 1, text)}
    final, nodes = _pack()
    _, warn = ls.apply(final, nodes, One())
    assert final["wv_weekly"]["yields"][0]["count"] == 15
    assert warn == ["laurel sources: 'Wizard's Vault Weekly Completion Chest' now gives 15 Laurel (config said 10): page used"]


def test_left_out_sources_are_listed_with_reasons():
    out = ls.CONFIG["left_out"]
    assert all(e["source"] and e["reason"] for e in out)
    assert any("Achievement point rewards" in e["source"] for e in out)
    assert any("WvW / PvP" in e["source"] for e in out)
    json.dumps(ls.CONFIG)
