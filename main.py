import dataCollection
import dataVisualization
import dataStoring

def main():



    #dataStoring.createTables()
    #dataStoring.populateSeasons()
    #dataStoring.populateTeams()
    #dataStoring.populatePlayers()
    #dataStoring.createPlayerTeamTable()
    #dataStoring.populateGameLogs()

    # run functions above to update for new nba games
    
    name, player_id = dataCollection.getID()
    if player_id == 'N/A':
        pass
    else:
        while True:
            type_of_stats_answer = input("Would you like current season stats or career stats? Type 0 for season stats or 1 for career stats: ")

            if type_of_stats_answer == str(0):
                year = dataCollection.getCurrentRegularSeasonDate()
                while True:
                    specific_answer = input("Would you like stats against a specific opponent or from every team? Enter a 0 for specific or 1 for every: ")

                    if specific_answer == str(1):
                        df = dataStoring.getRegularSeasonStatsFromDB(player_id, year)
                        stat, line, category, opponent = dataCollection.getBettingInfo(df)
                        dataVisualization.barPlot(stat, line, category, opponent)
                        break
                    elif specific_answer == str(0):

                        abbr = input("Enter the specific opponent with their abbreviation. (Ex: NYK or LAL): ")
                        opp = dataStoring.getTeam_id(abbr)
                        df = dataStoring.getSpecificOpponent(player_id, opp, season_str=year)
                        stat, line, category, opponent = dataCollection.getBettingInfo(df)
                        dataVisualization.barPlot(stat, line, category, opponent)
                        break
                    else:
                        print("Not a 0 or 1. Retry.")
                    
            elif type_of_stats_answer == str(1):
                    while True:
                        specific_answer = input("Would you like stats against a specific opponent or from every team? Enter a 0 for specific or 1 for every: ")

                        if specific_answer == str(1):
                            df = dataStoring.getAllStatsByPlayerFromDB(player_id)
                            stat, line, category, opponent = dataCollection.getBettingInfo(df)
                            dataVisualization.scatterPlot(stat, line, category)
                            break
                        elif specific_answer == str(0):
                            opp = input("Enter the specific opponent with their abbreviation. (Ex: NYK or LAL): ")
                            opp = dataStoring.getTeam_id(opp)
                            df = dataStoring.getSpecificOpponent(player_id, opp, season_str = None)
                            stat, line, category, opponent = dataCollection.getBettingInfo(df)
                            dataVisualization.barPlot(stat, line, category, opponent)
                            break
                        else:
                            print("Not a 0 or 1. Retry.")
                        
            else:
                print("Not a 0 or 1. Retry.")
                continue
            break




if __name__ == "__main__":
    main()