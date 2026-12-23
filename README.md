# NBA Player Prop Predictor

Predicts whether an NBA player will go over or under a betting line, using game logs from the NBA stats API and an XGBoost model.

The trained models are served by a REST API in [nbaAPI](https://github.com/Arxv15/nbaAPI.git).

## Results

Each season was tested with a model trained only on earlier seasons (points):

| Season | Model | Baseline | Player games |
|---|---|---|---|
| 2022-23 | 57.3% | 53.7% | 17,956 |
| 2023-24 | 58.0% | 53.9% | 20,706 |
| 2024-25 | 57.2% | 53.9% | 23,303 |
| 2025-26 | 57.9% | 54.4% | 25,848 |
| 2026-27 (through Dec) | 59.0% | 57.2% | 9,378 |

The baseline always picks the more common side. Accuracy also rises with the model's confidence:

| Confidence | Accuracy |
|---|---|
| 50-55% | 52.5% |
| 55-60% | 57.3% |
| 60-65% | 61.3% |
| 65%+ | 68.1% |

## How it works

1. **Collect:** downloads player game logs with `nba_api`
2. **Store:** saves them in a SQLite database
3. **Build features:** 84 features, including recent averages, season averages, opponent averages, rest days and home or away
4. **Train:** fits an XGBoost model on past seasons
5. **Predict:** gives the chance of going over a line the user enters

## Setup

```bash
pip install -r requirements.txt
python -c "import main; main.setupDatabase()"
python main.py
```

The database setup only runs once and can take an hour or more.

## Files

| File | Purpose |
|---|---|
| `main.py` | Menu dashboard |
| `dataCollection.py` | Downloads data from the NBA API |
| `dataStoring.py` | Creates, fills and reads the database |
| `dataVisualization.py` | Graphs stats against the betting line |
| `trainModel.py` | Builds features and trains the model |
| `backtest.py` | Tests the model season by season |
| `predict.py` | Predicts an upcoming game |
| `test_features.py` | Tests, run with `python -m pytest` |

## Limitations

- Backtest lines are each player's 10 game average, not real sportsbook lines, so the results do not show betting profit
- The database only includes players who are active today
- The model does not know about injuries or lineup changes