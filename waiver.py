"""Pick the free agents worth sending to the AI, kept free of Streamlit so it can be tested."""

# Lineup slots that accept more than one position. Every other slot is named after its position.
FLEX_SLOTS = {
    "FLEX": {"RB", "WR", "TE"},
    "WRRB_FLEX": {"RB", "WR"},
    "REC_FLEX": {"WR", "TE"},
    "SUPER_FLEX": {"QB", "RB", "WR", "TE"},
    "IDP_FLEX": {"DL", "LB", "DB"},
}
NON_LINEUP_SLOTS = {"BN", "IR", "TAXI"}


def startable_positions(roster_positions):
    """Return the positions a league can start, such as {"QB", "RB", "WR", "TE"}."""
    positions = set()
    for slot in roster_positions or []:
        if slot not in NON_LINEUP_SLOTS:
            positions |= FLEX_SLOTS.get(slot, {slot})
    return positions


def get_free_agents(players_data, league_owned_players, rookie_names, dynasty_rankings, roster_positions=None):
    """List players the manager could pick up, best first.

    Sleeper's player list also holds retired players and positions most leagues never start,
    so a player has to fit one of the league's lineup slots and be on an NFL team. Unsigned
    players stay in only if they are ranked or are rookies.

    Ranked players come first. The rest follow Sleeper's own search_rank, which also keeps the
    list useful when the dynasty rankings could not be loaded.
    """
    startable = startable_positions(roster_positions)
    rookies = set(rookie_names)
    found = []
    for pid, player in players_data.items():
        name = player.get("full_name")
        if not name or pid in league_owned_players:
            continue

        positions = player.get("fantasy_positions") or [player.get("position")]
        if startable and startable.isdisjoint(positions):
            continue

        rank = dynasty_rankings.get(name)
        if not player.get("team") and rank is None and name not in rookies:
            continue

        search_rank = player.get("search_rank")
        order = (
            rank if rank is not None else float("inf"),
            search_rank if search_rank is not None else float("inf"),
        )
        found.append((order, {
            "Name": name,
            "Position": player.get("position") or "UNK",
            "NFL Team": player.get("team") or "Unsigned",
            "Age": player.get("age") or "UNK",
            "Dynasty Rank": rank if rank is not None else "N/A",
            "Rookie": name in rookies,
        }))

    found.sort(key=lambda item: item[0])
    return [free_agent for _, free_agent in found]
