import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import raid_wings as rw  # noqa: E402

INSIGHT = {"loc:spirit_vale": 4, "loc:salvation_pass": 3, "loc:stronghold_of_the_faithful": 4,
           "loc:bastion_of_the_penitent": 4, "loc:hall_of_chains": 4, "loc:mythwright_gambit": 3,
           "loc:the_key_of_ahdashim": 3, "loc:mount_balrior": 3}


def _final():
    final = {w["activity"]: {"id": w["activity"], "name": w["name"],
                             "yields": [{"node_id": "currency:70", "count": INSIGHT[w["activity"]]}],
                             "guidance": {"text": "Raid", "wiki_url": "u"}} for w in rw.CONFIG["wings"]}
    for s in rw.bounty_sets():
        for e in s:
            final.setdefault(e["activity"], {"id": e["activity"], "name": e["name"], "yields": []})
    final["li:daily_raid_bounties"] = {"id": "li:daily_raid_bounties", "name": "x", "max_runs_per_week": 1,
                                       "yields": [{"node_id": "currency:70", "count": 28}]}
    nodes = {"currency:28": {"sources": [{"kind": "other"}]}, "currency:70": {"sources": []}}
    return final, nodes


def test_eight_wings_add_up_to_the_wiki_totals():
    rows = rw.wing_rows()   # raises when encounters + weekly achievement != the wiki Magnetite total
    assert [r["wing"] for r in rows] == list(range(1, 9))
    assert {r["activity"]: r["insight"] for r in rows} == INSIGHT   # wiki: 15 + 10 + 3 = 28
    assert {r["name"]: r["magnetite"] for r in rows}["Hall of Chains"] == 58


def test_every_wing_is_45_minutes_once_a_week():
    final, nodes = _final()
    stats, warn = rw.apply(final, nodes)
    rw.apply(final, nodes)   # idempotent
    assert not warn
    assert len(stats["wings"]) == 8
    for w in rw.CONFIG["wings"]:
        a = final[w["activity"]]
        assert a["est_minutes"] == 45.0 and a["max_runs_per_week"] == 1
    sv = final["loc:spirit_vale"]
    assert sv["yields"] == [{"node_id": "currency:70", "count": 4}, {"node_id": "currency:28", "count": 38}]
    assert sv["encounters"][0] == {"name": "Vale Guardian", "same_as": "fast:instances.raids:vale-guardian",
                                   "est_minutes": 5.0, "magnetite": 10, "insight": 1}
    assert nodes["currency:28"]["sources"][0] == {"kind": "activity", "inputs": [], "activity_id": "loc:spirit_vale"}


def test_daily_bounties_are_a_daily_row_with_the_rotation():
    final, nodes = _final()
    rw.apply(final, nodes)
    b = final["li:daily_raid_bounties"]
    assert b["max_runs_per_day"] == 1 and "max_runs_per_week" not in b
    assert b["est_minutes"] == 45.0 and b["yields"] == [{"node_id": "currency:70", "count": 4}]
    assert [len(s) for s in b["bounty_sets"]] == [6, 12, 12, 6]


def test_day_index_is_fixed_to_month_and_day():
    assert rw.day_index(dt.date(2026, 1, 1)) == 0
    assert rw.day_index(dt.date(2026, 2, 28)) == 58
    assert rw.day_index(dt.date(2026, 3, 1)) == 60 == rw.day_index(dt.date(2028, 3, 1))   # 2028 is a leap year
    assert rw.day_index(dt.date(2028, 2, 29)) == 59
    assert rw.day_index(dt.date(2026, 12, 5)) == 339


def test_bounties_on_a_day():
    # 2026-12-05: index 339; 339 mod 6 = 3, 339 mod 12 = 3
    names = [e["name"] for e in rw.bounties_on(dt.date(2026, 12, 5))]
    assert names == ["Gorseval the Multifarious", "Vale Guardian", "Samarog", "Harvest Temple"]
    assert rw.bounties_on(dt.date(2026, 12, 5))[0] == {"name": "Gorseval the Multifarious", "activity": "loc:spirit_vale",
                                                       "same_as": "fast:instances.raids:gorseval"}


def test_bounties_match_the_wiki_template():
    # wiki expandtemplates of Template:Raid Bounty week overview/data for 339, 60 and 365 (lookup cache 2026-12-05)
    names = lambda d: [e["name"] for e in rw.bounties_on(d)]   # noqa: E731
    assert names(dt.date(2026, 3, 1)) == ["Shiverpeaks Pass", "Aetherblade Hideout", "Slothasor", "Qadim"]
    assert names(dt.date(2026, 12, 31)) == ["Mursaat Overseer", "Cold War", "Twin Largos (Nikare and Kenut)",
                                            "Greer, the Blightbringer"]
