import pandas as pd
from nba_api.stats.static import players
from nba_api.stats.static import teams
from nba_api.stats.endpoints import CommonPlayerInfo



def getActivePlayers():
    p = players.get_active_players()
    return p

def getTeams():
    t = teams.get_teams()
    return t

def getID(p, name):
    for _ in p:
        if name == _['full_name']:
            print("Active player!")
            return _['id']
    print("Not active.")
    return None


def getCurrentTeam(player_id, t):
    print("Getting current team...")
    info = CommonPlayerInfo(player_id)
    df = info.get_data_frames()[0]
    team_id = df.loc[0, 'TEAM_ID']
    for _ in t:
        if team_id == _['id']:
            print("Found Team!")
            return _['full_name'], _['abbreviation'], team_id
    print("Not currently on team.")
    return None