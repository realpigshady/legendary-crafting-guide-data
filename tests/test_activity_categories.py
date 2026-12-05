import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import activity_categories as ac  # noqa: E402


def test_owner_list_and_no_group_clash():
    assert ac.CATEGORIES == ["Convergences", "CM Convergences", "Strikes", "CM Strikes",
                             "Raids", "CM Raids", "Fractals", "CM Fractals", "Festivals"]
    final = {"loc:spirit_vale": {"id": "loc:spirit_vale", "group": "g"}}
    ac.apply(final, {})
    assert final["loc:spirit_vale"] == {"id": "loc:spirit_vale", "group": "g", "category": "Raids"}


def test_convergences_and_their_cm_rows():
    assert ac.category_of("evt:public-con:outer_nayos") == ("Convergences", None)
    assert ac.category_of("cw:outer_nayos_weekly") == ("Convergences", None)
    assert ac.category_of("evt:public-con:nexus_of_eternity:cm") == ("CM Convergences", None)
    assert ac.category_of("evt:public-con:nexus_of_eternity:cm:hc-fine_rift_essence") == ("CM Convergences", None)
    assert ac.category_of("evt:public-con:nexus_of_eternity:hc-fine_rift_essence") == ("Convergences", None)


def test_wings_are_raids_and_single_encounters_are_strikes():
    assert ac.category_of("loc:mount_balrior", ["Raid"]) == ("Raids", None)
    assert ac.category_of("loc:aetherblade_hideout", ["Raid"]) == ("Strikes", None)
    assert ac.category_of("loc:guardian_s_glade", ["Raid"]) == ("Strikes", None)   # owner's sheet: unified strike
    assert ac.category_of("li:daily_raid_bounties") == ("Raids", None)
    cat, warn = ac.category_of("loc:some_new_raid", ["Raid"])
    assert cat == "Raids" and "neither raid list" in warn


def test_fractals_and_none():
    assert ac.category_of("loc:nightmare_fractal", ["Fractal"]) == ("Fractals", None)
    assert ac.category_of("loc:user_seikilos_sandbox", ["Fractal"]) == (None, None)
    assert ac.category_of("evt:core-fi:kessex_hills") == (None, None)       # open-world Fractal Incursions
    assert ac.category_of("loc:crucible_of_eternity", ["Dungeon"]) == (None, None)
    final = {"x": {"id": "x", "category": "Raids"}}
    ac.apply(final, {})
    assert "category" not in final["x"]


def test_config_categories_are_on_the_list():
    for cat in list(ac.CONFIG["ids"].values()) + list(ac.CONFIG["prefixes"].values()) + list(ac.CONFIG["place_types"].values()):
        assert cat in ac.CATEGORIES
    assert not set(ac.CONFIG["ids"]) & set(ac.CONFIG["none"])


def test_festival_activities_are_festivals_first():
    assert ac.category_of("loc:secret_lair_of_the_snowmen", ["Raid"], "Wintersday") == ("Festivals", None)
    assert ac.category_of("wiki:reach_the_finish_line_super_adventure_box", None, "Super Adventure Festival") == ("Festivals", None)
    assert ac.category_of("loc:user_seikilos_sandbox", ["Fractal"], "Halloween") == (None, None)   # none still wins
    final = {"evt:x": {"id": "evt:x", "festival": "Halloween"}}
    ac.apply(final, {})
    assert final["evt:x"]["category"] == "Festivals"


def test_mass_exclusion_edges():
    # owner 2026-12-05 11:16 / 12:42: both fractal vendor hubs stay reachable; Quickplay runs only former strikes
    assert ac.category_of("loc:mistlock_observatory", ["Fractal"]) == (None, None)
    assert ac.category_of("loc:fractals_of_the_mists", ["Dungeon"]) == (None, None)   # gathering area, vendors
    assert ac.category_of("li:weekly_quickplay_raid_milestones") == ("Strikes", None)
    assert ac.category_of("li:daily_raid_bounties") == ("Raids", None)
