import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import convergences as cv  # noqa: E402

PAGE = """== Rewards ==
! Daily
* {{rewards item|Spirit Shard}}
* {{rewards item|Amalgamated Gemstone|chance=chance|qty=1}}
! Repeatable
** {{rewards item|Fine Rift Essence|qty=12-25}} (25-50 with [[Convergence Mastery]])
! Failure
** {{rewards item|Fine Rift Essence|qty=6}}
== Walkthrough ==
"""


def test_first_listing_is_the_success_table():
    assert cv.first_listing(PAGE, "Fine Rift Essence") == 37.5   # the Convergence Mastery amount (25-50)
    assert cv.first_listing(PAGE, "Fine Rift Essence", mastery=False) == 18.5
    assert cv.first_listing(PAGE, "Spirit Shard") == 1
    assert cv.first_listing(PAGE, "Amalgamated Gemstone") is None   # chance only


def test_contains_by_chance():
    text = """* {{contains|Piece of Rare Unidentified Gear|qty=3|chance=Guaranteed}}
** {{contains|Amalgamated Gemstone|chance=Choice}}
** {{contains|Fine Rift Essence|qty=100|chance=Choice}}"""
    assert cv.contains(text, "Choice") == {"amalgamatedgemstone": 1.0, "fineriftessence": 100.0}
    assert cv.contains(text, "Guaranteed") == {"pieceofrareunidentifiedgear": 3.0}


def test_tier_items_sum_over_tiers():
    text = """{{Achievement table row
| id = 9447
| tier rewards = 1;Unstable Rift Motivation;1
2;Convergence Extraction;1
3;Convergence Extraction;2
}}"""
    assert cv.tier_items(text, "9447")["convergenceextraction"] == 3


def test_mastery_note_without_link_and_in_notes():
    a = "== Rewards ==\n** {{rewards item|Masterwork Rift Essence|qty=5-10}} (10-20 with Convergence Mastery)\n"
    b = "== Rewards ==\n** {{rewards item|Rare Rift Essence|qty=2-5|notes=5-10 with [[Convergence Mastery]]}}\n"
    assert cv.first_listing(a, "Masterwork Rift Essence") == 15
    assert cv.first_listing(b, "Rare Rift Essence") == 7.5


def test_qty_jackpot_is_left_out():
    assert cv.qty("2-5, 10") == 3.5
    assert cv.qty("25-50, 125") == 37.5


def test_gold_sizes_by_section():
    text = """; Daily completion of [[Demon Knight]], [[Dreadwing (NPC)|Dreadwing]], or [[Decima]] <!-- 101751 -->
* {{contains|Fine Rift Essence|qty=24-50|chance=Guaranteed|notes=x}} <small>(As two drops)</small>
; Daily completion of [[Umbriel]] or [[Greer]], or first time completion of any boss
* {{contains|Fine Rift Essence|qty=72-150|chance=Guaranteed}}
== Variants =="""
    got = cv.gold_sizes(text)
    small = next(v for k, v in got.items() if "Demon Knight" in k)
    large = next(v for k, v in got.items() if "Umbriel" in k)
    assert small == {"fineriftessence": 37.0} and large == {"fineriftessence": 111.0}


def test_failure_tier_listed_first_is_skipped():
    # Nexus of Eternity since revid 3223941 (2026-12-08): one map meta table, failure tiers first
    page = """== Rewards ==
;Daily [[Bonus Chest]]
* {{rewards item|Spirit Shard}}
! Tier 2
* {{rewards item|Fine Rift Essence|qty=8|chance=guaranteed|notes=Failure|hide notes=y}}
* {{rewards item|Masterwork Rift Essence|qty=3|chance=guaranteed|notes=Failure|hide notes=y}}
! Tier 4
* {{rewards item|Fine Rift Essence|qty=12-25|notes=25-50 with [[Convergence Mastery]]}}
* {{rewards item|Masterwork Rift Essence|qty=5-10|notes=10-20 with [[Convergence Mastery]]}}
== Walkthrough ==
"""
    assert cv.first_listing(page, "Fine Rift Essence") == 37.5
    assert cv.first_listing(page, "Masterwork Rift Essence") == 15
    assert cv.first_listing(page, "Fine Rift Essence", mastery=False) == 18.5
    assert cv.first_listing(page, "Spirit Shard") == 1


def test_weekly_cm_tier_rewards_by_name():
    # Convergences: Outer Nayos (revid 3212703): the weekly CM row sits next to the normal weekly row
    text = """{{Achievement table row
| name = (Weekly) Convergences: Outer Nayos
| tier rewards = 1;Unstable Rift Motivation;1
2;Convergence Extraction;1
| id = 7706
}}
{{Achievement table row
| name = (Weekly) Challenge Mode Convergences: Outer Nayos
| tier rewards = 1;Piece of Rare Unidentified Gear;2
2;Piece of Rare Unidentified Gear;3
3;Magnificent Convergence Extraction;1
4;Piece of Rare Unidentified Gear;5
5;Magnificent Convergence Extraction;1
| id = 8464
}}"""
    got = cv.tier_items(text, "(Weekly) Challenge Mode Convergences: Outer Nayos")
    assert got == {"pieceofrareunidentifiedgear": 10, "magnificentconvergenceextraction": 2}
    cw = cv.CONFIG["convergences"]["evt:public-con:outer_nayos"]["cm"]["weekly"]
    assert (cw["containers"], cw["gear"]) == (2, 10)


def test_cm_gold_weights_sum_to_one_and_nexus_is_assumed():
    for c in cv.CONFIG["convergences"].values():
        g = c["cm"]["gold"]
        assert not g or abs(sum(g.values()) - 1) < 1e-9
        assert set(g) <= set(cv.CONFIG["cm_chests"]["gold_sizes"])
        assert c["cm"].get("weekly", {}).get("container") in cv.CONFIG["cm_weekly_containers"]
    nexus = cv.CONFIG["convergences"]["evt:public-con:nexus_of_eternity"]["cm"]
    assert nexus["gold_assumed"] and nexus["why"].startswith("assumed") and nexus["gold_text"].startswith("assumed")
