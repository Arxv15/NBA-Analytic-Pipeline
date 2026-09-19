import pandas as pd
from nba_api.stats.static import players
from nba_api.stats.static import teams
from nba_api.stats.endpoints import CommonPlayerInfo

#determines whether inputted name is an active player and returns their player id
def getID():
    name = input("Enter the player's full name(Ex: LeBron James): ")
    p = players.get_active_players()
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
    info = CommonPlayerInfo(player_id) #list of dataframes
    df = info.get_data_frames()[0]  # gets first one
    team_id = df.loc[0, 'TEAM_ID']
    for _ in t:
        if team_id == _['id']:
            print("Found Team!")
            return _['full_name'], _['abbreviation'], team_id
    print("Not currently on team.")
    return None