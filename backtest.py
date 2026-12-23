import numpy as np
import pandas as pd
import trainModel


def backtest(data, columns, stat, num_seasons=5):
    line_df = trainModel.add_line(data, stat)
    latest = line_df["SEASON"].max()
    all_picks = []

    print(f"\nBacktest for {stat}")
    for season in range(latest - num_seasons + 1, latest + 1): #tests one season at a time, oldest first
        train_df = line_df[line_df["SEASON"] < season] #only seasons before the one being tested
        test_df = line_df[line_df["SEASON"] == season]

        model = trainModel.train(train_df, columns, stat)
        accuracy, baseline = trainModel.evaluate(model, test_df, columns, stat)
        print(f"{season}-{str(season + 1)[2:]}: model {accuracy:.1%} | baseline {baseline:.1%} | {len(test_df)} player games")

        chance_over = model.predict_proba(test_df[columns + ["LINE"]])[:, 1] #column 1 is the chance of going over
        went_over = test_df[stat] > test_df["LINE"]
        picks = pd.DataFrame({
            "confidence": np.maximum(chance_over, 1 - chance_over), #how sure the model is of the side it picked
            "correct": (chance_over > 0.5) == went_over
        })
        all_picks.append(picks)

    return pd.concat(all_picks)


def confidence_table(picks):
    groups = pd.cut(picks["confidence"], bins=[0.5, 0.55, 0.6, 0.65, 1], labels=["50-55%", "55-60%", "60-65%", "65%+"], include_lowest=True)
    table = picks.groupby(groups, observed=True)["correct"].agg(["count", "mean"]) #how many picks and how often they were right
    table.columns = ["picks", "accuracy"]
    table["accuracy"] = (table["accuracy"] * 100).round(1)
    return table


if __name__ == "__main__":
    data, columns = trainModel.build(trainModel.load())
    for stat in ["PTS", "REB", "AST"]:
        picks = backtest(data, columns, stat)
        print(confidence_table(picks))