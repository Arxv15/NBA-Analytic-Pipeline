import sqlalchemy
import dataCollection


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
        sqlalchemy.Column('team_id', sqlalchemy.Integer, sqlalchemy.ForeignKey('teams.team_id'))
    )

game_logs = sqlalchemy.Table(
        'game_logs',
        metadata,
        sqlalchemy.Column('Game_ID', sqlalchemy.String, primary_key=True),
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
        sqlalchemy.Column('opp_team_id', sqlalchemy.Integer, sqlalchemy.ForeignKey('teams.team_id'))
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
            else:
                team_name, abbr, team_id = result
            statement = sqlalchemy.insert(players).values(
                player_id = _['id'],
                full_name = _['full_name'],
                team_id = team_id
            ).prefix_with("OR IGNORE")
            connect.execute(statement)
        connect.commit()


def createPlayerTeamTable():
    with engine.connect() as connect:
        connect.execute(sqlalchemy.text("""
            CREATE TABLE playerTeam AS
            SELECT players.player_id, players.full_name, teams.team_id, teams.full_name AS team_name, teams.abbreviation
            FROM players
            JOIN teams ON players.team_id = teams.team_id
        """))
        connect.commit()