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
    assert cv.first_listing(PAGE, "Fine Rift Essence") == 18.5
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
