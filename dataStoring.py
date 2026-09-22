import sqlalchemy
import dataCollection
import time


metadata = sqlalchemy.MetaData()
engine = sqlalchemy.create_engine('sqlite:///nba_stats.db')

seasons = sqlalchemy.Table(
        'seasons',
        metadata,
        sqlalchemy.Column('SEASON_ID', sqlalchemy.String, primary_key=True),
        sqlalchemy.Column('start', sqlalchemy.Integer),
        sqlalchemy.Column('end', sqlalchemy.Integer)
    )

teams = sqlalchemy.Table(
        'teams',
        metadata,
        sqlalchemy.Column('team_id', sqlalchemy.Integer, primary_key=True),
        sqlalchemy.Column('abbreviation', sqlalchemy.String),
        sqlalchemy.Column('full_name', sqlalchemy.String)
    )

players = sqlalchemy.Table(
        'players',
        metadata,
        sqlalchemy.Column('player_id', sqlalchemy.Integer, primary_key=True),
        sqlalchemy.Column('full_name', sqlalchemy.String),
        sqlalchemy.Column('from_year', sqlalchemy.Integer),
        sqlalchemy.Column('team_id', sqlalchemy.Integer, sqlalchemy.ForeignKey('teams.team_id'))
    )

game_logs = sqlalchemy.Table(
        'game_logs',
        metadata,
        sqlalchemy.Column('Game_ID', sqlalchemy.String),
        sqlalchemy.Column('player_id', sqlalchemy.Integer, sqlalchemy.ForeignKey('players.player_id')),
        sqlalchemy.Column('SEASON_ID', sqlalchemy.String, sqlalchemy.ForeignKey('seasons.SEASON_ID')),
        sqlalchemy.Column('GAME_DATE', sqlalchemy.String),
        sqlalchemy.Column('MATCHUP', sqlalchemy.String),
        sqlalchemy.Column('PTS', sqlalchemy.Integer),
        sqlalchemy.Column('AST', sqlalchemy.Integer),
        sqlalchemy.Column('REB', sqlalchemy.Integer),
        sqlalchemy.Column('STL', sqlalchemy.Integer),
        sqlalchemy.Column('BLK', sqlalchemy.Integer),
        sqlalchemy.Column('TOV', sqlalchemy.Integer),
        sqlalchemy.Column('FG3M', sqlalchemy.Integer),
        sqlalchemy.Column('PR', sqlalchemy.Integer),
        sqlalchemy.Column('PA', sqlalchemy.Integer),
        sqlalchemy.Column('PRA', sqlalchemy.Integer),
        sqlalchemy.Column('RA', sqlalchemy.Integer),
        sqlalchemy.Column('BS', sqlalchemy.Integer),
        sqlalchemy.Column('F', sqlalchemy.Float),
        sqlalchemy.Column('DD', sqlalchemy.Boolean),
        sqlalchemy.Column('TD', sqlalchemy.Boolean),
        sqlalchemy.Column('team_id', sqlalchemy.Integer, sqlalchemy.ForeignKey('teams.team_id')),
        sqlalchemy.Column('opp_team_id', sqlalchemy.Integer, sqlalchemy.ForeignKey('teams.team_id')),
        sqlalchemy.PrimaryKeyConstraint('Game_ID', 'player_id', name='pk_game_logs')
    )


def createTables():
    metadata.create_all(engine)


def populateSeasons():
    current = int(dataCollection.getCurrentRegularSeasonDate().split('-')[0])
    seasons_list = []
    for _ in range(2003, current + 1):
        SEASON_ID = f"{_}-{str(_ + 1)[2:]}"
        seasons_list.append({
            "SEASON_ID": SEASON_ID,
            "start": _,
            "end": _ + 1,
        })
    with engine.connect() as connect:
        for _ in seasons_list:
            statement = sqlalchemy.insert(seasons).values(**_).prefix_with("OR IGNORE", dialect="sqlite")
            connect.execute(statement)
        connect.commit()

def populateTeams():
    team_list = dataCollection.teams.get_teams()
    with engine.connect() as connect:
        for _ in team_list:
            statement = sqlalchemy.insert(teams).values(
                team_id = _['id'],
                abbreviation = _['abbreviation'],
                full_name = _['full_name']
            ).prefix_with("OR IGNORE")
            connect.execute(statement)
        connect.commit()

def populatePlayers():
    active_players = dataCollection.players.get_active_players()
    teams = dataCollection.teams.get_teams()
    with engine.connect() as connect:
        for _ in active_players:
            result = dataCollection.getCurrentTeam(_['id'], teams)
            if result is None:
                team_id = None
                from_year = None
            else:
                team_name, abbr, team_id, from_year = result
            statement = sqlalchemy.insert(players).values(
                player_id = _['id'],
                full_name = _['full_name'],
                team_id = team_id,
                from_year = from_year
            ).prefix_with("OR IGNORE")
            connect.execute(statement)
        connect.commit()


def createPlayerTeamTable():
    with engine.connect() as connect:
        connect.execute(sqlalchemy.text("""
            CREATE TABLE IF NOT EXISTS playerTeam AS
            SELECT players.player_id, players.full_name, players.from_year, teams.team_id, teams.full_name AS team_name, teams.abbreviation
            FROM players
            JOIN teams ON players.team_id = teams.team_id
        """))
        connect.commit()


def populateGameLogs():
    active_players = dataCollection.players.get_active_players()
    teams_list = dataCollection.teams.get_teams()
    abbr_to_team_id = {t['abbreviation']: t['id'] for t in teams_list}

    with engine.connect() as connect:
        rows = connect.execute(
        sqlalchemy.select(players.c.player_id, players.c.from_year)
        ).fetchall()
        from_year_map = {r.player_id: r.from_year for r in rows}

        current_season = dataCollection.getCurrentRegularSeasonDate()
        end_year = int(current_season.split('-')[0])

        for player in active_players:
            player_id = player['id']
            start_year = from_year_map.get(player_id) or 2003

            for year in range(start_year, end_year + 1):
                season_str = f"{year}-{str(year + 1)[2:]}"

                try:
                    df = dataCollection.getRegularSeasonStats(player_id, season_str)
                except Exception as e:
                    print(f"Error fetching {player_id} {season_str}: {e}")
                    continue
                time.sleep(0.5)

                if df.empty:
                    continue

                df['PR'] = df['PTS'] + df['REB']
                df['PA'] = df['PTS'] + df['AST']
                df['PRA'] = df['PTS'] + df['REB'] + df['AST']
                df['RA'] = df['REB'] + df['AST']
                df['BS'] = df['BLK'] + df['STL']
                df['F'] = (
                    df['PTS'] * 1 +
                    df['REB'] * 1.2 +
                    df['AST'] * 1.5 +
                    df['BLK'] * 3 +
                    df['STL'] * 3 +
                    df['TOV'] * -1
                )

                stat_cols = df[['PTS', 'AST', 'REB', 'STL', 'BLK']]
                double_count = (stat_cols >= 10).sum(axis=1)
                df['DD'] = double_count >= 2
                df['TD'] = double_count >= 3

                for _, row in df.iterrows():
                    matchup = row['MATCHUP']
                    team_abbr = matchup.split(" ")[0]
                    if " vs. " in matchup:
                        opp_abbr = matchup.split("vs. ")[-1]
                    else:
                        opp_abbr = matchup.split("@ ")[-1]

                    team_id = abbr_to_team_id.get(team_abbr)
                    opp_team_id = abbr_to_team_id.get(opp_abbr)

                    statement = sqlalchemy.insert(game_logs).values(
                        Game_ID=row['Game_ID'],
                        player_id=player_id,
                        SEASON_ID=season_str,
                        GAME_DATE=row['GAME_DATE'],
                        MATCHUP=matchup,
                        PTS=int(row['PTS']),
                        AST=int(row['AST']),
                        REB=int(row['REB']),
                        STL=int(row['STL']),
                        BLK=int(row['BLK']),
                        TOV=int(row['TOV']),
                        FG3M=int(row['FG3M']),
                        PR=int(row['PR']),
                        PA=int(row['PA']),
                        PRA=int(row['PRA']),
                        RA=int(row['RA']),
                        BS=int(row['BS']),
                        F=float(row['F']),
                        DD=bool(row['DD']),
                        TD=bool(row['TD']),
                        team_id=team_id,
                        opp_team_id=opp_team_id,
                    ).prefix_with("OR IGNORE", dialect="sqlite")
                    connect.execute(statement)

                connect.commit()