# NBA Analytics Project

A lightweight NBA analytics framework built on top of **nba_api** that calculates advanced basketball metrics using **Dean Oliver's Four Factors** and possession-based analytics.

The project automatically loads NBA team data directly from the NBA Stats API and provides tools for analyzing teams at both the **single-game** and **season** level.

---

## Features

### Data Retrieval

- Automatic season game retrieval via `nba_api`
- Team lookup by full team name
- Opponent game matching using NBA Game IDs
- Automatic opponent stat enrichment

### Traditional Statistics

- Points Scored
- Points Allowed
- Field Goal Statistics
- Three Point Statistics
- Free Throw Statistics
- Rebounds
- Turnovers

### Advanced Analytics

#### Possessions

Dean Oliver possession estimate:

```text
Possessions = FGA - OREB + TOV + (0.44 × FTA)
```

#### Offensive Rating (ORtg)

Points scored per 100 possessions.

```text
ORtg = (Points Scored / Possessions) × 100
```

#### Defensive Rating (DRtg)

Points allowed per 100 possessions.

```text
DRtg = (Points Allowed / Possessions) × 100
```

#### Net Rating

Point differential per 100 possessions.

```text
Net Rating = ORtg - DRtg
```

#### Dean Oliver's Four Factors

##### Effective Field Goal Percentage (eFG%)

Accounts for the extra value of three-point field goals.

```text
eFG% = (FGM + 0.5 × 3PM) / FGA
```

##### Turnover Percentage (TOV%)

Measures the percentage of possessions ending in a turnover.

```text
TOV% = TOV / (FGA + 0.44 × FTA + TOV)
```

##### Offensive Rebound Percentage (ORB%)

Measures how often a team rebounds its own missed shots.

```text
ORB% = OREB / (OREB + Opponent DREB)
```

##### Free Throw Rate (FT Rate)

Measures how frequently a team reaches the free throw line.

```text
FT Rate = FTA / FGA
```

---

## Project Structure

### BoxScore

Represents a single team's box score from an NBA game.

Stores all traditional statistics and provides possession calculations.

#### Key Methods

```python
possessions()
```

Returns estimated possessions using Dean Oliver's formula.

---

### GameStats

Provides advanced analytics for a single game.

#### Key Methods

```python
offensive_rating()
defensive_rating()
net_rating()
four_factors()
plot_four_factors()
plot_net_rating()
compare(other_game)
```

---

### SeasonStats

Aggregates all games played by a team and calculates season-wide analytics.

#### Key Methods

```python
season_record()
season_win_percentage()
season_offensive_rating()
season_defensive_rating()
season_net_rating()
season_four_factors()
plot_four_factors()
plot_net_rating()
compare(other_season)
```

---

### Team

Loads NBA team game logs from the NBA Stats API.

Responsible for:

- Team identification
- Game retrieval
- Opponent enrichment
- BoxScore creation
- Game searching

#### Key Methods

```python
get_game(game_id)
get_game_id(opponent_abbreviation)
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/Wenker-ed/BSAN350_Final_Project.git

cd nba-analytics-project
```

### Create Virtual Environment

#### Windows

```bash
python -m venv .venv

.venv\Scripts\activate
```

#### Linux / macOS

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Requirements

```bash
pip install -r requirements.txt
```

---

## Quick Start

### Load Team Data

```python
from nba_analytics import Team

lakers = Team("Los Angeles Lakers", "2024-25")

print(len(lakers.games))
```

---

### Access Individual Games

```python
game_ids = lakers.get_game_id("BOS")

game = lakers.get_game(game_ids[0])

print(game.points_scored)
print(game.points_allowed)
```

---

### Game Analytics

```python
from nba_analytics import GameStats

game_stats = GameStats("Lakers", game)

print(game_stats.offensive_rating())
print(game_stats.defensive_rating())
print(game_stats.net_rating())
```

Example Output:

```text
115.4
108.1
7.3
```

---

### Four Factors

```python
efg, tov, orb, ft = game_stats.four_factors()

print(
    f"eFG%: {efg:.2f}, "
    f"TOV%: {tov:.2f}, "
    f"ORB%: {orb:.2f}, "
    f"FT Rate: {ft:.2f}"
)
```

Example Output:

```text
eFG%: 56.4
TOV%: 12.3
ORB%: 31.8
FT Rate: 24.6
```

---

### Season Analytics

```python
from nba_analytics import SeasonStats

season = SeasonStats(lakers)

print(season.season_record())
print(season.season_win_percentage())

print(season.season_offensive_rating())
print(season.season_defensive_rating())
print(season.season_net_rating())
```

Example Output:

```text
(50, 32)
60.98%

117.5
111.4
6.1
```

---

### Team Comparison

```python
lakers = Team("Los Angeles Lakers", "2024-25")
celtics = Team("Boston Celtics", "2024-25")

lakers_stats = SeasonStats(lakers)
celtics_stats = SeasonStats(celtics)

lakers_stats.compare(celtics_stats)
```

---

### Visualizations

#### Four Factors

```python
season.plot_four_factors()
```

Displays a bar chart showing:

- eFG%
- TOV%
- ORB%
- FT Rate

#### Ratings

```python
season.plot_net_rating()
```

Displays a bar chart showing:

- Offensive Rating
- Defensive Rating
- Net Rating

---

## Example Workflow

```python
from nba_analytics import Team, SeasonStats

celtics = Team("Boston Celtics", "2024-25")

stats = SeasonStats(celtics)

print("Record:", stats.season_record())
print("Net Rating:", stats.season_net_rating())

stats.plot_four_factors()
```

---

## Analytics References

### Dean Oliver - Basketball on Paper

The possession estimates, ratings, and Four Factors methodology used throughout this project are based on:

> Dean Oliver, Basketball on Paper: Rules and Tools for Performance Analysis

Additional Resources:

- https://www.basketball-reference.com
- https://www.nba.com/stats

---

## Future Improvements

Potential additions include:

- Pace
- True Shooting Percentage (TS%)
- Assist Percentage (AST%)
- Rebound Percentage (TRB%)
- Player-level Analytics
- Team Ranking Dashboards
- Interactive Plotly Visualizations
- Shot Charts
- CSV / Excel Export
- Playoff Analytics

---

## Authors

**Eddie Wenker**  
**Rayden Rivers**

---
