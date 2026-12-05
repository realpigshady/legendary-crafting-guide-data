import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import raid_wings as rw  # noqa: E402


def _final():
    final = {w["activity"]: {"id": w["activity"], "name": w["name"], "yields": [{"node_id": "currency:70", "count": 3}],
                             "guidance": {"text": "Raid", "wiki_url": "u"}} for w in rw.CONFIG["wings"]}
    final["li:daily_raid_bounties"] = {"id": "li:daily_raid_bounties", "name": "x", "max_runs_per_week": 1,
                                       "yields": [{"node_id": "currency:70", "count": 28}]}
    nodes = {"currency:28": {"sources": [{"kind": "other"}]}, "currency:70": {"sources": []}}
    return final, nodes


def test_eight_wings_shards_add_up_to_the_wiki_totals():
    rows = rw.wing_rows()   # raises when encounters + weekly achievement != the wiki total
    assert [r["wing"] for r in rows] == list(range(1, 9))
    assert {r["name"]: r["magnetite"] for r in rows}["Hall of Chains"] == 58


def test_wing_is_timed_only_when_every_encounter_has_a_time():
    final, nodes = _final()
    stats, warn = rw.apply(final, nodes)
    rw.apply(final, nodes)   # idempotent
    assert not warn
    assert final["loc:bastion_of_the_penitent"]["est_minutes"] == 22.5
    assert final["loc:mount_balrior"]["est_minutes"] == 19.5          # "Cleanse the camp" is a step, not an encounter
    assert "est_minutes" not in final["loc:spirit_vale"]             # Spirit Woods has no time
    assert sorted(stats["timed_wings"]) == ["Bastion of the Penitent", "Mount Balrior", "Mythwright Gambit"]
    sv = final["loc:spirit_vale"]
    assert sv["max_runs_per_week"] == 1
    assert sv["yields"] == [{"node_id": "currency:70", "count": 3}, {"node_id": "currency:28", "count": 38}]
    assert sv["encounters"][0] == {"name": "Vale Guardian", "same_as": "fast:instances.raids:vale-guardian",
                                   "est_minutes": 5.0, "magnetite": 10}
    assert nodes["currency:28"]["sources"][0] == {"kind": "activity", "inputs": [], "activity_id": "loc:spirit_vale"}


def test_daily_bounties_become_a_daily_row():
    final, nodes = _final()
    rw.apply(final, nodes)
    b = final["li:daily_raid_bounties"]
    assert b["max_runs_per_day"] == 1 and "max_runs_per_week" not in b
    assert b["est_minutes"] == 45.0 and b["yields"] == [{"node_id": "currency:70", "count": 4}]
