import dataCollection

def main():
    name = input("Enter the player's full name(Ex: LeBron James): ")
    active_players = dataCollection.getActivePlayers()
    teams = dataCollection.getTeams()
    print(name, active_players, teams)


if __name__ == "__main__":
    main()