from pathlib import Path
import pandas as pd
import dataCollection
import trainModel

EXPORT_PATH = Path(__file__).parent / "export"
STATS = ["PTS", "REB", "AST", "FG3M", "PRA"]


def add_blank_games(df, active_players, teams):
    today = pd.Timestamp.today().normalize()
    blank_games = []
    for i, player in enumerate(active_players):
        blank_games.append({
            "player_id": player["id"],
            "opp_team_id": teams[i % len(teams)]["id"],
            "HOME": 0,
            "GAME_DATE": today,
            "SEASON": df["SEASON"].max()
        })
    return pd.concat([df, pd.DataFrame(blank_games)], ignore_index=True)


def export_models(played, columns):
    for stat in STATS:
        model = trainModel.train(trainModel.add_line(played, stat), columns, stat)
        model.save_model(EXPORT_PATH / f"{stat}.json")
        print(f"Saved {stat} model")


def export_players(played, blank, columns, active_players):
    names = {player["id"]: player["full_name"] for player in active_players}
    last_games = played.groupby("player_id")["GAME_DATE"].max()
    player_columns = [c for c in columns if "_avg" in c and not c.startswith("opp_")]

    players = blank[["player_id"] + player_columns].copy()
    players.insert(1, "name", players["player_id"].map(names))
    players.insert(2, "last_game", players["player_id"].map(last_games))
    players = players.dropna(subset=["last_game"]) #removes players who have never played
    players.to_csv(EXPORT_PATH / "players.csv", index=False)
    print(f"Saved {len(players)} players")


def export_opponents(blank, columns, teams):
    abbreviations = {team["id"]: team["abbreviation"] for team in teams}
    opponent_columns = [c for c in columns if c.startswith("opp_")]

    opponents = blank[["opp_team_id"] + opponent_columns].drop_duplicates("opp_team_id").copy() #one row per team
    opponents.insert(1, "abbreviation", opponents["opp_team_id"].map(abbreviations))
    opponents.to_csv(EXPORT_PATH / "opponents.csv", index=False)
    print(f"Saved {len(opponents)} opponents")


if __name__ == "__main__":
    EXPORT_PATH.mkdir(exist_ok=True) #makes the folder if it isn't there
    active_players = dataCollection.players.get_active_players()
    teams = dataCollection.teams.get_teams()

    df = add_blank_games(trainModel.load(), active_players, teams)
    data, columns = trainModel.build(df)
    played = data[data["PTS"].notna()] #real games
    blank = data[data["PTS"].isna()]

    export_models(played, columns)
    export_players(played, blank, columns, active_players)
    export_opponents(blank, columns, teams)