import pandas as pd
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

from nba_api.stats.static import players
from nba_api.stats.static import teams
from nba_api.stats.endpoints import CommonPlayerInfo
from nba_api.stats.endpoints import playercareerstats
from nba_api.stats.endpoints import playergamelog

import datetime
import time
#had to add sleeps after API calls as it kept giving errors

#determines whether inputted name is an active player and returns their player id
def getID():
    name = input("Enter the player's full name(Ex: LeBron James): ")
    p = players.get_active_players()
    time.sleep(1)
    for _ in p:
        if name.lower() == _['full_name'].lower():
            print("Active player!")
            return name, _['id']
    print("Not active.")
    return name, 'N/A'

#uses player id to determine current team id
#loops through list of all nba teams
#returns player's current team name, abbreviation, and team_id
def getCurrentTeam(player_id):
    print("Getting current team...")
    t = teams.get_teams()
    time.sleep(1)
    info = CommonPlayerInfo(player_id, timeout=30) #list of dataframes
    time.sleep(1)
    df = info.get_data_frames()[0]  # gets first one
    team_id = df.loc[0, 'TEAM_ID']
    for _ in t:
        if team_id == _['id']:
            print("Found Team!")
            return _['full_name'], _['abbreviation'], team_id
    print("Not currently on team.")
    return None

#returns the current NBA season in date form
def getCurrentRegularSeasonDate():
    current_year = datetime.datetime.now().year
    current_month = datetime.datetime.now().month
    print(f"The date is {current_month}/{current_year}.")
    # nba regular season starts in october and ends in april
    if current_month >= 10:
        start = current_year
        end = current_year + 1
    else:
        start = current_year - 1
        end = current_year
    # I want the date formatted like XXXX-XX.
    # example 2014-15
    if end % 100 > 9:
        end = end % 100
    else:
        end = '0' + str(end % 100)
    print(f"The current regular season is {start}-{end}.")
    return f"{start}-{end}"

#returns the regular season stats for specific year
def getRegularSeasonStats(player_id, year):
    log = playergamelog.PlayerGameLog(player_id, year, 'Regular Season', timeout=30)
    df = log.get_data_frames()[0]
    df.drop(columns = ['VIDEO_AVAILABLE'])
    print(df)
    return df
    


#gets every seeason the player has been in the NBA for
#loops over every seasons and returns data frame with all stats
def getAllStatsByPlayer(player_id):
    career = playercareerstats.PlayerCareerStats(player_id, timeout=30)
    time.sleep(1)
    career_df = career.get_data_frames()[0]
    seasons = career_df['SEASON_ID'].tolist()
    full_df = pd.DataFrame()
    for _ in seasons:
        stats_df = getRegularSeasonStats(player_id, _)
        full_df = pd.concat([stats_df, full_df])
        time.sleep(1)
    print(full_df)
    return full_df




