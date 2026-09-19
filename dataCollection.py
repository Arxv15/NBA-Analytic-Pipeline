from nba_api.stats.static import players
from nba_api.stats.static import teams



def getActivePlayers():
    p = players.get_active_players()
    return p

def getTeams():
    t = teams.get_teams()
    return t