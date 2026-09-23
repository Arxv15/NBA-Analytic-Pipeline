import sqlite3
import pandas as pd
import numpy as np
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score

stats = ["PTS", "REB", "AST", "STL", "BLK", "TOV", "FG3M","PRA", "PR", "PA", "RA", "DD", "TD"]
binary_statas = ["DD", "TD"]

# options for amount of games in average
averages = [3, 5, 10, 20]

# Base raw stats that are used to build others
base_stats = ["PTS", "REB", "AST", "STL", "BLK", "TOV", "FG3M"]

def load():
    connection = sqlite3.connect('nba_stats.db')
    df = pd.read_sql_query("SELECT * FROM game_logs", connection)
    connection.close()
    copy = df.copy()
    copy['GAME_DATE'] = pd.to_datetime(copy['GAME_DATE']) #converts from string to usable datetime
    df['SEASON'] = copy['SEASON_ID'].str[:4].astype(int) # turns year into int
    copy['HOME'] = copy['MATCHUP'].str.contains('vs.').astype(int) # home game is 1 and away is 0
    copy = copy.sort_values(['player_id', 'GAME_DATE']).reset_index(drop = True) # when sorting indexes are scrambled so drop and create new ones
    return copy


