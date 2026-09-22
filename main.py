import dataCollection
import dataVisualization
import dataStoring

def main():
    #dataStoring.createTables()
    #dataStoring.populateSeasons()
    #dataStoring.populateTeams()
    #dataStoring.populatePlayers()
    #dataStoring.createPlayerTeamTable()
    dataStoring.populateGameLogs()
    
    #name, player_id = dataCollection.getID()
    #if player_id == 'N/A':
        #pass
    #else:
        #team_name, abbr, team_id = dataCollection.getCurrentTeam(player_id)
        #print(f"{name} currently plays for the {team_name}({abbr}).")

        #while True:
            #answer = input("Would you like current season stats or career stats? Type 0 for season stats or 1 for career stats: ")
            #if answer == str(0):
                #year = dataCollection.getCurrentRegularSeasonDate()
                #df = dataCollection.getRegularSeasonStats(player_id, year)
                #stat, line, category, opponent = dataCollection.getBettingInfo(df)
                #print(stat)
                #dataVisualization.barPlot(stat, line, category, opponent)
                #break
            #elif answer == str(1):
                #df = dataCollection.getAllStatsByPlayer(player_id)
                #stat, line, category, opponent = dataCollection.getBettingInfo(df)
                #print(stat)
                #dataVisualization.scatterPlot(stat, line, category)
                #break
            #else:
                #print("Not a 0 or 1. Retry.")




if __name__ == "__main__":
    main()