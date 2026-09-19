import dataCollection

def main():
    name, player_id = dataCollection.getID()
    if player_id == 'N/A':
        pass
    else:
        team_name, abbr, team_id = dataCollection.getCurrentTeam(player_id)
        print(f"{name} currently plays for the {team_name}({abbr}).")



if __name__ == "__main__":
    main()