import dataCollection

def main():
    name = input("Enter the player's full name(Ex: LeBron James): ")
    active_players = dataCollection.getActivePlayers()
    teams = dataCollection.getTeams()
    player_id = dataCollection.getID(active_players, name)
    team_name, abbr, team_id = dataCollection.getCurrentTeam(player_id, teams)
    print(f"{name} currently plays for the {team_name}({abbr}).")



if __name__ == "__main__":
    main()