import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from waiver import get_free_agents, startable_positions

SUPERFLEX_LEAGUE = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "SUPER_FLEX", "BN", "BN"]


def player(name, position="WR", team="MIN", search_rank=100, **extra):
    return {
        "full_name": name,
        "position": position,
        "fantasy_positions": [position],
        "team": team,
        "age": 25,
        "search_rank": search_rank,
        **extra,
    }


class StartablePositionsTests(unittest.TestCase):
    def test_flex_slots_expand_and_bench_is_ignored(self):
        self.assertEqual(startable_positions(["WRRB_FLEX", "BN", "TAXI"]), {"RB", "WR"})
        self.assertEqual(startable_positions(["REC_FLEX"]), {"WR", "TE"})
        self.assertEqual(startable_positions(SUPERFLEX_LEAGUE), {"QB", "RB", "WR", "TE"})

    def test_idp_slots(self):
        self.assertEqual(startable_positions(["DEF", "K", "IDP_FLEX"]), {"DEF", "K", "DL", "LB", "DB"})

    def test_missing_settings(self):
        self.assertEqual(startable_positions(None), set())


class GetFreeAgentsTests(unittest.TestCase):
    def names(self, players, owned=(), rookies=(), rankings=None, slots=SUPERFLEX_LEAGUE):
        players = {str(i): p for i, p in enumerate(players)}
        return [p["Name"] for p in get_free_agents(players, set(owned), rookies, rankings or {}, slots)]

    def test_leaves_out_retired_and_unstartable_players(self):
        players = [
            player("Retired Receiver", team=None),
            player("Left Tackle", position="OT"),
            player("Kicker", position="K"),
            player("Real Option"),
        ]
        self.assertEqual(self.names(players), ["Real Option"])

    def test_leaves_out_rostered_players(self):
        self.assertEqual(self.names([player("Mine"), player("Free")], owned={"0"}), ["Free"])

    def test_unsigned_players_stay_if_ranked_or_rookies(self):
        players = [
            player("Unsigned Nobody", team=None),
            player("Unsigned Star", team=None),
            player("Undrafted Rookie", team=None),
        ]
        names = self.names(players, rookies=["Undrafted Rookie"], rankings={"Unsigned Star": 40})
        self.assertEqual(names, ["Unsigned Star", "Undrafted Rookie"])

    def test_ranked_players_first_then_sleeper_order(self):
        players = [
            player("No Rank At All", search_rank=None),
            player("Sleeper 200", search_rank=200),
            player("Sleeper 50", search_rank=50),
            player("Dynasty 90", search_rank=900),
            player("Dynasty 12", search_rank=800),
        ]
        self.assertEqual(
            self.names(players, rankings={"Dynasty 90": 90, "Dynasty 12": 12}),
            ["Dynasty 12", "Dynasty 90", "Sleeper 50", "Sleeper 200", "No Rank At All"],
        )

    def test_secondary_position_counts(self):
        both = player("Two Way", position="DB", fantasy_positions=["DB", "WR"])
        self.assertEqual(self.names([both]), ["Two Way"])

    def test_position_is_used_when_fantasy_positions_is_missing(self):
        players = [
            player("Tight End", position="TE", fantasy_positions=None),
            player("Guard", position="G", fantasy_positions=None),
        ]
        self.assertEqual(self.names(players), ["Tight End"])

    def test_no_position_filter_without_league_slots(self):
        self.assertEqual(self.names([player("Kicker", position="K")], slots=None), ["Kicker"])

    def test_missing_details_are_labelled(self):
        rookie = player("Rookie", team=None, age=None)
        [row] = get_free_agents({"1": rookie}, set(), ["Rookie"], {}, SUPERFLEX_LEAGUE)
        self.assertEqual(row, {
            "Name": "Rookie",
            "Position": "WR",
            "NFL Team": "Unsigned",
            "Age": "UNK",
            "Dynasty Rank": "N/A",
            "Rookie": True,
        })


if __name__ == "__main__":
    unittest.main()
