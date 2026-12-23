import pandas as pd
import trainModel


#makes a small fake season: 3 players on one team play 10 games against the same opponent
def make_games(season=2024):
    rows = []
    for game in range(10):
        for player in range(3):
            row = {stat: 0 for stat in trainModel.stats}
            row["PTS"] = 10 + game + player
            row["player_id"] = player
            row["opp_team_id"] = 1
            row["SEASON"] = season
            row["GAME_DATE"] = pd.Timestamp(season, 11, 1) + pd.Timedelta(days=game)
            row["HOME"] = 1
            rows.append(row)
    return pd.DataFrame(rows).sort_values(["player_id", "GAME_DATE"]).reset_index(drop=True)


def test_line_ends_in_half():
    df = pd.DataFrame({"PTS_avg_last10": [24.3, 24.9, 25.0]})
    lines = trainModel.add_line(df, "PTS")["LINE"].tolist()
    assert lines == [24.5, 24.5, 25.5]


def test_season_average_restarts():
    df = pd.concat([make_games(2023), make_games(2024)]).sort_values(["player_id", "GAME_DATE"]).reset_index(drop=True)
    data, columns = trainModel.build(df)
    new_season = data[(data["player_id"] == 0) & (data["SEASON"] == 2024)].sort_values("GAME_DATE")
    assert pd.isna(new_season["PTS_avg_season"].iloc[0]) #no games yet this season
    assert new_season["PTS_avg_season"].iloc[1] == 10 #only the first game counts


def test_no_data_leakage():
    df = make_games()
    last_day = df["GAME_DATE"].max()
    changed = df.copy()
    changed.loc[changed["GAME_DATE"] == last_day, "PTS"] = 999

    before, columns = trainModel.build(df)
    after, columns = trainModel.build(changed)
    before = before[before["GAME_DATE"] == last_day].sort_values("player_id")[columns]
    after = after[after["GAME_DATE"] == last_day].sort_values("player_id")[columns]
    pd.testing.assert_frame_equal(before, after)