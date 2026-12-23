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
    load_df['GAME_DATE'] = pd.to_datetime(load_df['GAME_DATE']) #converts from string to usable datetime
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

        averages_df[f"{s}_avg_season"] = (
            averages_df.groupby("player_id")["shift"]
            .expanding(min_periods=1) #takes the average of all rows with one as the minimum
            .mean()
            .reset_index(level=0, drop=True)
        )
        averages_df = averages_df.drop(columns=["shift"])
    return averages_df


def opponent_averages(df, stats):

    opponent_averages_df = df.copy()
    opponent_averages_df = opponent_averages_df.sort_values("GAME_DATE").reset_index(drop=True)

    for s in stats:
            name = f"opp_allowed_{s}_avg"
            shift = opponent_averages_df.groupby("opp_team_id")[s].shift(1)
            opponent_averages_df["shift"] = shift
            opponent_averages_df[name] = (
                opponent_averages_df.groupby("opp_team_id")["shift"]
                .expanding(min_periods=5) #needs minimum of 5 rows
                .mean()
                .reset_index(level=0, drop=True)
            )
            opponent_averages_df = opponent_averages_df.drop(columns=["shift"])

            league_avg = opponent_averages_df[s].shift(1).expanding(min_periods=1).mean() #because minimum is 5, if there aren't 5 rows, a league average is calculated
            opponent_averages_df[name] = opponent_averages_df[name].fillna(league_avg)

    return opponent_averages_df

def build(df):
    load_df = df.copy()
    rest_df = restDays(load_df)
    averages_df = player_averages(rest_df, base_stats + composite_stats + binary_stats)
    opponent_averages_df = opponent_averages(averages_df, base_stats)

    columns = [c for c in opponent_averages_df.columns if "_avg" in c]
    columns += ["REST", "HOME"]

    return opponent_averages_df, columns

