import sqlite3
import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score
from pathlib import Path


DB_PATH = Path(__file__).parent / 'nba_stats.db'
stats = ["PTS", "REB", "AST", "STL", "BLK", "TOV", "FG3M", "PRA", "PR", "PA", "RA", "BS", "DD", "TD", "F"]
binary_stats = ["DD", "TD"]

# options for amount of games in average
averages = [3, 5, 10, 20]

# Base raw stats that are used to build others
base_stats = ["PTS", "REB", "AST", "STL", "BLK", "TOV", "FG3M"]
composite_stats = ["PRA", "PR", "PA", "RA", 'BS', 'F']



def load():
    connection = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM game_logs", connection)
    connection.close()
    load_df = df.copy()
    load_df['GAME_DATE'] = pd.to_datetime(load_df['GAME_DATE'], format='%b %d, %Y') #Apr 21, 2021
    load_df['SEASON'] = load_df['SEASON_ID'].str[:4].astype(int) # turns year into int
    load_df['HOME'] = load_df['MATCHUP'].str.contains('vs.').astype(int) # home game is 1 and away is 0
    load_df = load_df.sort_values(['player_id', 'GAME_DATE']).reset_index(drop = True) # when sorting indexes are scrambled so drop and create new ones
    return load_df


def restDays(df):
    rest = df.copy()
    rest['REST'] = rest.groupby('player_id')['GAME_DATE'].diff().dt.days.fillna(5) #groups player id's together and computes difference in game dates and places 5 on first games
    return rest


def player_averages(df, stats):
    averages_df = df.copy()
    for s in stats:
        shift = averages_df.groupby("player_id")[s].shift(1) #shifts every row down 1
        averages_df["shift"] = shift
        for a in averages:
            name = f'{s}_avg_last{a}'
            averages_df[name] = (
            averages_df.groupby("player_id")["shift"]
            .rolling(a, min_periods=1) #takes the average of 'a' rows where the minimum row needed is 1
            .mean()
            .reset_index(level=0, drop=True) #removes stacked index
        )

            averages_df["season_shift"] = averages_df.groupby(["player_id", "SEASON"])[s].shift(1) #same shift but restarts every season
        averages_df[f"{s}_avg_season"] = (
            averages_df.groupby(["player_id", "SEASON"])["season_shift"]
            .expanding(min_periods=1) #takes the average of all rows with one as the minimum
            .mean()
            .reset_index(level=[0, 1], drop=True) #two levels because we grouped by two columns
        )
        averages_df = averages_df.drop(columns=["shift", "season_shift"])
    return averages_df


def opponent_averages(df, stats):

    opponent_averages_df = df.copy()
    opponent_averages_df = opponent_averages_df.sort_values("GAME_DATE").reset_index(drop=True)

    #one row per game for each opponent, holding what the average player did against them
    games = opponent_averages_df.groupby(["opp_team_id", "SEASON", "GAME_DATE"])[stats].mean().reset_index()

    for s in stats:
        name = f"opp_allowed_{s}_avg"
        games["shift"] = games.groupby(["opp_team_id", "SEASON"])[s].shift(1) #shifts one full game, not one player
        games[name] = (
            games.groupby(["opp_team_id", "SEASON"])["shift"]
            .expanding(min_periods=5) #needs minimum of 5 games
            .mean()
            .reset_index(level=[0, 1], drop=True)
        )

    games = games.drop(columns=stats + ["shift"]) #keeps only the new averages and the columns to match on
    opponent_averages_df = opponent_averages_df.merge(games, on=["opp_team_id", "SEASON", "GAME_DATE"], how="left")

    for s in stats:
        name = f"opp_allowed_{s}_avg"
        league_avg = opponent_averages_df.groupby("GAME_DATE")[s].mean().shift(1).expanding(min_periods=1).mean() #league average using only earlier dates
        opponent_averages_df[name] = opponent_averages_df[name].fillna(opponent_averages_df["GAME_DATE"].map(league_avg)) #used when there aren't 5 games yet

    return opponent_averages_df

def build(df):
    load_df = df.copy()
    rest_df = restDays(load_df)
    averages_df = player_averages(rest_df, base_stats + composite_stats + binary_stats)
    opponent_averages_df = opponent_averages(averages_df, base_stats)

    columns = [c for c in opponent_averages_df.columns if "_avg" in c]
    columns += ["REST", "HOME"]

    return opponent_averages_df, columns


def add_line(df, stat):
    line_df = df.dropna(subset=[f"{stat}_avg_last10"]).copy() #a player's first game ever has no past average so drop it
    if stat in binary_stats:
        line_df["LINE"] = 0.5 #DD and TD are yes or no, so above 0.5 means yes
    else:
        line_df["LINE"] = np.floor(line_df[f"{stat}_avg_last10"]) + 0.5 #rounds down then adds .5
    return line_df


def split_seasons(df):
    test_season = df["SEASON"].max() - 1 #last full season
    train_df = df[df["SEASON"] < test_season]
    test_df = df[df["SEASON"] >= test_season]
    return train_df, test_df


def shift_lines(df, stat):
    if stat in binary_stats:
        return df
    shifted_df = df.copy()
    spread = max(1, round(shifted_df[stat].std() / 2)) #bigger stats like PTS move more than small ones like BLK
    random = np.random.default_rng(42)
    shifted_df["LINE"] += random.integers(-spread, spread + 1, len(shifted_df))
    shifted_df["LINE"] = shifted_df["LINE"].clip(lower=0.5)
    return shifted_df


def train(df, columns, stat):
    train_df = shift_lines(df, stat)
    over = (train_df[stat] > train_df["LINE"]).astype(int) #1 if the player went over and 0 if under
    model = XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42)
    #n_estimators builds 200 small trees that correct the mistakes of the trees before it
    #max_depth at 4 keeps trees small so they don't memorize
    #learning_rate at 0.05 keeps corrections small
    model.fit(train_df[columns + ["LINE"]], over)
    return model


def evaluate(model, df, columns, stat):
    over = (df[stat] > df["LINE"]).astype(int)
    predictions = model.predict(df[columns + ["LINE"]])
    accuracy = accuracy_score(over, predictions)
    baseline = max(over.mean(), 1 - over.mean())
    return accuracy, baseline


if __name__ == "__main__":
    data, columns = build(load())
    for stat in ["PTS", "REB", "AST"]:
        line_df = add_line(data, stat)
        train_df, test_df = split_seasons(line_df)
        model = train(train_df, columns, stat)
        accuracy, baseline = evaluate(model, test_df, columns, stat)
        print(f"{stat}: model {accuracy:.1%} | baseline {baseline:.1%} | tested on {len(test_df)} games")

