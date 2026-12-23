import pandas as pd
import dataCollection
import dataVisualization
import dataStoring
import trainModel
import backtest
import predict


#only needed once, to build the database from nothing
def setupDatabase():
    dataStoring.createTables()
    dataStoring.populateSeasons()
    dataStoring.populateTeams()
    dataStoring.populatePlayers()
    dataStoring.createPlayerTeamTable()
    dataStoring.populateGameLogs()


#keeps asking until the user types 0 or 1
def askZeroOrOne(question):
    while True:
        answer = input(question)
        if answer in ["0", "1"]:
            return int(answer)
        print("Not a 0 or 1. Retry.")


#keeps asking until the user types a real team, returns the team id
def askOpponent():
    while True:
        abbr = input("Enter the opponent's abbreviation (Ex: NYK or LAL): ").upper()
        try:
            return dataStoring.getTeam_id(abbr)
        except IndexError: #getTeam_id finds no rows when the team doesn't exist
            print("Team not found. Retry.")


def viewStats():
    name, player_id = dataCollection.getID()
    if player_id == 'N/A':
        return

    career = askZeroOrOne("Type 0 for current season stats or 1 for career stats: ")
    every_team = askZeroOrOne("Type 0 for a specific opponent or 1 for every team: ")

    season = None if career else dataCollection.getCurrentRegularSeasonDate()
    if every_team and career:
        df = dataStoring.getAllStatsByPlayerFromDB(player_id)
    elif every_team:
        df = dataStoring.getRegularSeasonStatsFromDB(player_id, season)
    else:
        df = dataStoring.getSpecificOpponent(player_id, askOpponent(), season_str=season)

    if df.empty:
        print("No games found.")
        return

    df['GAME_DATE'] = pd.to_datetime(df['GAME_DATE'], format='%b %d, %Y')
    df = df.sort_values('GAME_DATE') #oldest game on the left of the graph
    stat, line, category, opponent = dataCollection.getBettingInfo(df)
    if every_team and career:
        dataVisualization.scatterPlot(stat, line, category) #too many games to label each one
    else:
        dataVisualization.barPlot(stat, line, category, opponent)


def updateSeason():
    print("This takes at least 5 minutes.")
    dataStoring.populateSeasons()
    dataStoring.populateGameLogs(current_only=True)
    print("Season updated!")


#run after trades and at the start of every season
#at the start of a season, first run this in the terminal to get rookies: pip install --upgrade nba_api
def updatePlayers():
    print("This takes at least 5 minutes.")
    dataStoring.populateTeams()
    dataStoring.populatePlayers()
    dataStoring.createPlayerTeamTable()
    print("Players and teams updated!")


def runBacktest():
    stat = input("Enter a stat (Ex: PTS, REB, AST, 3PM, PRA): ").upper()
    if stat == "3PM":
        stat = "FG3M" #name of the column in the database
    if stat not in trainModel.stats:
        print("Not an available stat.")
        return
    print("Running backtest...")
    data, columns = trainModel.build(trainModel.load())
    picks = backtest.backtest(data, columns, stat)
    print(backtest.confidence_table(picks))


def predictGame():
    name, player_id = dataCollection.getID()
    if player_id == 'N/A':
        return
    df = dataStoring.getAllStatsByPlayerFromDB(player_id)
    if df.empty:
        print("No games found.")
        return

    opp_team_id = askOpponent()
    home = askZeroOrOne("Type 0 for an away game or 1 for a home game: ")
    _, line, category, _ = dataCollection.getBettingInfo(df) #only need the line and stat name here
    stat = "FG3M" if category == "3PM" else category

    print("Training model...")
    chance_over = predict.predict(player_id, opp_team_id, home, stat, line)
    if chance_over > 0.5:
        print(f"{name}: OVER {line} {category} ({chance_over:.1%} confident)")
    else:
        print(f"{name}: UNDER {line} {category} ({1 - chance_over:.1%} confident)")


def main():
    while True:
        print("\n===== NBA Prop Dashboard =====")
        print("1. View player stats")
        print("2. Update current season")
        print("3. Update players and teams")
        print("4. Run backtest")
        print("5. Predict next game")
        print("6. Quit")
        choice = input("Choose an option: ")

        if choice == "1":
            viewStats()
        elif choice == "2":
            updateSeason()
        elif choice == "3":
            updatePlayers()
        elif choice == "4":
            runBacktest()
        elif choice == "5":
            predictGame()
        elif choice == "6":
            break
        else:
            print("Not an option. Retry.")


if __name__ == "__main__":
    main()