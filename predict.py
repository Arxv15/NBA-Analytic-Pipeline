import pandas as pd
import trainModel


def add_next_game(df, player_id, opp_team_id, home, date):
    next_game = pd.DataFrame([{
        "player_id": player_id,
        "opp_team_id": opp_team_id,
        "HOME": home,
        "GAME_DATE": date,
        "SEASON": df["SEASON"].max()
    }])
    return pd.concat([df, next_game], ignore_index=True)


def predict(player_id, opp_team_id, home, stat, line):
    today = pd.Timestamp.today().normalize()
    df = add_next_game(trainModel.load(), player_id, opp_team_id, home, today)
    data, columns = trainModel.build(df)

    played = data[data[stat].notna()] #every real game
    upcoming = data[data[stat].isna()].copy() #only the blank row we added
    upcoming["LINE"] = line #uses the real betting line instead of the 10 game average

    model = trainModel.train(trainModel.add_line(played, stat), columns, stat)
    chance_over = model.predict_proba(upcoming[columns + ["LINE"]])[0, 1] #first row, chance of going over
    return float(chance_over)