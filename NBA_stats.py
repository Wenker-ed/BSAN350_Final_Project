"""
NBA Analytics Project
=====================

A lightweight NBA analytics framework built on top of the nba_api package.

This module loads NBA team game data directly from the NBA Stats API and
provides advanced basketball analytics based on Dean Oliver's possession-based
metrics.

Notes
-----
Dean Oliver identified four factors that most strongly
contribute to winning basketball games:

1. Shooting (eFG%)
2. Turnovers (TOV%)
3. Rebounding (ORB%)
4. Free Throws (FT Rate)

These metrics form the basis of many modern NBA analytics models.

Features
--------
- Automatic season data retrieval from nba_api
- Game-level box score representation
- Estimated Possessions
- Offensive Rating (ORtg)
- Defensive Rating (DRtg)
- Net Rating
- Dean Oliver's Four Factors
- Team-to-Team Comparisons
- Season Aggregation
- Matplotlib Visualizations

Classes
-------
BoxScore
    Represents a single game's box score statistics.

GameStats
    Provides advanced analytics for a single game.

SeasonStats
    Provides season-level aggregated analytics.

Team
    Loads and stores a team's season data from nba_api.

Dependencies
------------
nba_api
matplotlib
numpy

Example
-------
>>> lakers = Team("Los Angeles Lakers", "2024-25")

>>> season = SeasonStats(lakers)

>>> season.season_record()
(50, 32)

>>> season.season_net_rating()
6.85

>>> season.plot_four_factors()

Authors
------
Eddie Wenker & Rayden Rivers

References
----------
Dean Oliver - Basketball on Paper
https://www.basketball-reference.com
https://www.nba.com/stats
"""
from nba_api.stats.static import players, teams
from nba_api.stats.endpoints import teamgamelog
import matplotlib.pyplot as plt
import numpy as np


class BoxScore:
    """
    Represents a team's box score for a single NBA game.

    Stores traditional box score statistics and provides methods used
    to calculate advanced analytics such as estimated possessions,
    offensive rating, defensive rating, net rating, and Dean Oliver's
    Four Factors.

    Will be used to store each game's box score for a team.
    Loaded in internally in the Team class.

    Attributes
    ----------
        team : str
            Team name.

        opponent : str
            Opponent team abbreviation.

        points_scored : int
            Total points scored by the team.

        points_allowed : int
            Total points scored by the opponent.

        field_goals_attempted : int
            Number of field goal attempts (FGA).

        field_goals_made : int
            Number of field goals made (FGM).

        three_point_attempted : int
            Number of three-point attempts (3PA).

        three_point_made : int
            Number of three-pointers made (3PM).

        free_throws_attempted : int
            Number of free throw attempts (FTA).

        free_throws_made : int
            Number of free throws made (FTM).

        turnovers : int
            Total turnovers committed.

        offensive_rebounds : int
            Total offensive rebounds (OREB).

        defensive_rebounds : int
            Total defensive rebounds (DREB).

        defensive_rebounds_allowed : int
            Opponent defensive rebounds.

        offensive_rebounds_allowed : int
            Opponent offensive rebounds.

        total_rebounds : int, optional
            Total rebounds (offensive + defensive).

        total_rebounds_allowed : int, optional
            Total rebounds allowed by the opponent.

        game_id : str, optional
            Unique identifier for the game.

        estimated_possessions : float, optional
            Estimated number of possessions for the team.
    """

    def __init__(self, team, opponent, points_scored=0, points_allowed=0, field_goals_attempted=0, field_goals_made=0,
                 three_point_attempted=0, three_point_made=0, free_throws_attempted=0, free_throws_made=0,
                 turnovers=0, offensive_rebounds=0, defensive_rebounds=0, defensive_rebounds_allowed=0,
                 offensive_rebounds_allowed=0,
                 ):
        """
        Initialize a BoxScore object.

        Parameters
        ----------
        team : str
            Team name.

        opponent : str
            Opponent team abbreviation.

        points_scored : int, optional
            Points scored by the team.

        points_allowed : int, optional
            Points scored by the opponent.

        field_goals_attempted : int, optional
            Total field goal attempts.

        field_goals_made : int, optional
            Total field goals made.

        three_point_attempted : int, optional
            Total three-point attempts.

        three_point_made : int, optional
            Total three-pointers made.

        free_throws_attempted : int, optional
            Total free throw attempts.

        free_throws_made : int, optional
            Total free throws made.

        turnovers : int, optional
            Total turnovers committed.

        offensive_rebounds : int, optional
            Total offensive rebounds.

        defensive_rebounds : int, optional
            Total defensive rebounds.

        defensive_rebounds_allowed : int, optional
            Opponent defensive rebounds.

        offensive_rebounds_allowed : int, optional
            Opponent offensive rebounds.

        Generated Attributes
        ------
        total_rebounds : int, optional
            Total rebounds (offensive + defensive).

        total_rebounds_allowed : int, optional
            Total rebounds allowed by the opponent.

        game_id : str | None
            Unique identifier for the game.

        estimated_possessions : float
            Estimated number of possessions for the team.   

        Notes
        -----
        The following attributes are generated automatically
        during object initialization:

        - total_rebounds
        - total_rebounds_allowed
        - game_id
        - estimated_possessions

        Raises
        ------
        Exception:
            If statistical values fail consistency validation.
        """
        self.team = team
        self.opponent = opponent
        self.points_scored = points_scored
        self.points_allowed = points_allowed
        self.field_goals_attempted = field_goals_attempted
        self.field_goals_made = field_goals_made
        self.three_point_attempted = three_point_attempted
        self.three_point_made = three_point_made
        self.free_throws_attempted = free_throws_attempted
        self.free_throws_made = free_throws_made
        self.turnovers = turnovers
        self.offensive_rebounds = offensive_rebounds
        self.defensive_rebounds = defensive_rebounds
        self.defensive_rebounds_allowed = defensive_rebounds_allowed
        self.offensive_rebounds_allowed = offensive_rebounds_allowed
        self.total_rebounds = self.offensive_rebounds + self.defensive_rebounds
        self.total_rebounds_allowed = self.offensive_rebounds_allowed + \
            self.defensive_rebounds_allowed
        self.game_id = None
        self.estimated_possessions = self.possessions()
        self._check_consistency()

    def _check_consistency(self):
        """
        Validate box score statistics.

        Ensures all values are logically valid and
        basketball statistics are internally consistent.

        Validation Rules
        ----------
        - Points cannot be negative.
        - Field goals made cannot exceed attempts.
        - Three-pointers made cannot exceed field goals made.
        - Three-point attempts cannot exceed field goal attempts.
        - Free throws made cannot exceed attempts.
        - Rebounds and turnovers cannot be negative.

        Raises
        ------
        Exception:
            If any invalid statistical combination exists.

        """

        if self.points_scored < 0 or self.points_allowed < 0:
            raise Exception("Points cannot be negative.")
        if self.field_goals_made > self.field_goals_attempted:
            raise Exception("fgm cannot exceed fga.")
        if self.three_point_attempted > self.field_goals_attempted:
            raise Exception("3pa cannot exceed fga.")
        if self.three_point_made > self.field_goals_made:
            raise Exception("3pm cannot exceed fgm.")
        if self.free_throws_made > self.free_throws_attempted:
            raise Exception("ftm cannot exceed fta.")
        if self.turnovers < 0:
            raise Exception("Turnovers cannot be negative.")
        if self.offensive_rebounds < 0:
            raise Exception("Offensive rebounds cannot be negative.")
        if self.defensive_rebounds < 0:
            raise Exception("Defensive rebounds cannot be negative.")
        if self.defensive_rebounds_allowed < 0:
            raise Exception("Defensive rebounds allowed cannot be negative.")
        if self.offensive_rebounds_allowed < 0:
            raise Exception("Offensive rebounds allowed cannot be negative.")
        if self.free_throws_attempted < 0:
            raise Exception("Free throws attempted cannot be negative.")
        if self.free_throws_made < 0:
            raise Exception("Free throws made cannot be negative.")
        if self.field_goals_attempted < 0:
            raise Exception("Field goals attempted cannot be negative.")
        if self.field_goals_made < 0:
            raise Exception("Field goals made cannot be negative.")
        if self.three_point_attempted < 0:
            raise Exception("Three-point attempts cannot be negative.")
        if self.three_point_made < 0:
            raise Exception("Three-point made cannot be negative.")

    def possessions(self):
        """
        Estimate team possessions using Dean Oliver's formula.

        Formula
        -------
        Possessions = FGA - OREB + TOV + (0.44 * FTA)

        Definitions
        ----------
        FGA: Field Goal Attempts

        OREB: Offensive Rebounds

        TOV: Turnovers

        FTA: Free Throw Attempts

        Notes
        -----
        The 0.44 coefficient estimates the percentage of free
        throw attempts that end a possession.

        Returns
        -------
        float:
            Estimated number of possessions.
        """

        return self.field_goals_attempted - self.offensive_rebounds + self.turnovers + 0.44 * self.free_throws_attempted


class GameStats:
    """
    Advanced analytics for a single game.

    Provides possession-based metrics including
    Offensive Rating, Defensive Rating, Net Rating,
    Dean Oliver's Four Factors, team comparisons,
    and visualization tools.

    Attributes
    ----------
    team_name : str
        Team name.

    box_score : BoxScore
        Box score object containing game statistics.

    possessions : float
        Estimated possessions for the game.

    Examples
    --------
    >>> game = lakers.games[0]
    >>> stats = GameStats("Lakers", game)
    >>> stats.net_rating()
    8.7
    """

    def __init__(self, team_name, box_score):
        """
        Initialize game-level advanced statistics.

        Parameters
        ----------
        team_name : str
            Team name.

        box_score : BoxScore
            BoxScore object containing game statistics.
        """
        self.team_name = team_name
        self.box_score = box_score
        self.possessions = self.box_score.possessions()

    def offensive_rating(self):
        """
        Calculate Offensive Rating.

        Offensive Rating represents the number of points scored
        per 100 possessions.

        Formula:
            Offensive Rating =
            (Points Scored / Possessions) * 100

        Returns
        -------
        float:
            Offensive Rating.
        """
        return 100 * (self.box_score.points_scored / self.possessions) if self.possessions > 0 else 0

    def defensive_rating(self):
        """
        Calculate Defensive Rating.

        Defensive Rating represents how many points
        a team allows per 100 possessions.

        Formula
        -----
        Defensive Rating = (Points Allowed / Possessions) * 100

        Returns
        -------
        float:
            Defensive Rating.
        """
        return 100 * (self.box_score.points_allowed / self.possessions) if self.possessions > 0 else 0

    def net_rating(self):
        """
        Calculate Net Rating.

        Net Rating represents the difference between Offensive Rating and Defensive Rating.

        Formula
        -----
        Net Rating = Offensive Rating - Defensive Rating

        Returns
        -------
        float:
            Net Rating.
        """
        return self.offensive_rating() - self.defensive_rating()

    def four_factors(self):
        """Dean Oliver's Four Factors.

        Four Factors are a set of key statistics that help evaluate a team's performance in basketball.

        Four Factors
        -----
        Effective Field Goal Percentage (eFG%): 
            The percentage of field goal attempts that result in a made field goal, taking into account the value of three-pointers.
        Turnover Percentage (TOV%): 
            The percentage of possessions that end in a turnover.
        Offensive Rebound Percentage (ORB%): 
            The percentage of the team's own missed shots that are rebounded by the team.
        Free Throw Rate (FT Rate): 
            The ratio of free throws attempted to field goals attempted, indicating how often a team gets to the free throw line.

        Formulas
        -----
        eFG% = (FGM + 0.5 * 3PM) / FGA

        TOV% = TOV / (FGA + 0.44 * FTA + TOV)

        ORB% = OREB / (OREB + opponent DREB)

        FT Rate = FTA / FGA

        Returns
        -------
        tuple[float, float, float, float]:
            (
                eFG%,
                TOV%,
                ORB%,
                FT Rate
            )

        Examples
        --------
        >>> game_stats.four_factors()
        (54.3, 12.1, 28.6, 21.2)
        """
        # Calculate the four factors based on the team's box score.
        eFG_percentage = (self.box_score.field_goals_made + 0.5 * self.box_score.three_point_made) / self.box_score.field_goals_attempted * 100 \
            if self.box_score.field_goals_attempted > 0 \
            else 0  # eFG% approximation
        TOV_denominator = self.box_score.field_goals_attempted + 0.44 * \
            self.box_score.free_throws_attempted + self.box_score.turnovers
        TOV_percentage = (self.box_score.turnovers / TOV_denominator) * 100 \
            if TOV_denominator > 0 \
            else 0  # TOV%
        ORB_percentage = (self.box_score.offensive_rebounds / (self.box_score.offensive_rebounds + self.box_score.defensive_rebounds_allowed)) * 100 \
            if (self.box_score.offensive_rebounds + self.box_score.defensive_rebounds_allowed) > 0 \
            else 0  # ORB%
        FT_rate = (self.box_score.free_throws_attempted / self.box_score.field_goals_attempted) * 100 \
            if self.box_score.field_goals_attempted > 0 \
            else 0  # FT Rate

        return eFG_percentage, TOV_percentage, ORB_percentage, FT_rate

    def plot_four_factors(self):
        """
        Display a bar chart of Dean Oliver's Four Factors.

        Metrics visualized
        -----
        - eFG%
        - TOV%
        - ORB%
        - FT Rate

        Returns
        -------
        None
        """
        efg, tov, orb, ft = self.four_factors()
        labels = ['eFG%', 'TOV%', 'ORB%', 'FT Rate']
        values = [efg, tov, orb, ft]
        plt.bar(labels, values)
        plt.title(f"Four Factors for {self.team_name}")
        plt.show()

    def plot_net_rating(self):
        """
        Display a bar chart of team ratings.
        -----
        - Offensive Rating
        - Defensive Rating
        - Net Rating

        Returns
        -------
        None
        """
        plt.bar(['Offensive', 'Defensive', 'Net'], [
                self.offensive_rating(), self.defensive_rating(), self.net_rating()])
        plt.title(f"Ratings for {self.team_name}")
        plt.show()

    def compare(self, other_team_game):
        """
        Compare advanced statistics against another game.

        Displays
        -----
        - Net Rating comparison
        - Four Factor comparison

        Parameters
        ----------
        other_team_game : GameStats
            Another GameStats object.

        Returns
        -------
        None
        """
        print(f"Comparing {self.team_name} game against {(self.box_score.opponent)} vs {other_team_game.team_name} game against {(other_team_game.box_score.opponent)}")
        print(
            f"Offensive Rating: {self.offensive_rating():.2f} vs {other_team_game.offensive_rating():.2f}")
        print(
            f"Defensive Rating: {self.defensive_rating():.2f} vs {other_team_game.defensive_rating():.2f}")
        print(
            f"Net Rating: {self.net_rating():.2f} vs {other_team_game.net_rating():.2f}")
        team_factors = self.four_factors()
        other_team_factors = other_team_game.four_factors()
        print(
            f"Four Factors: eFG%: {team_factors[0]:.2f}, TOV%: {team_factors[1]:.2f}, ORB%: {team_factors[2]:.2f}, FT Rate: {team_factors[3]:.2f}")
        print(
            f"vs eFG%: {other_team_factors[0]:.2f}, TOV%: {other_team_factors[1]:.2f}, ORB%: {other_team_factors[2]:.2f}, FT Rate: {other_team_factors[3]:.2f}")
        return None


class SeasonStats():
    """
    Provides season-level analytics for a Team.

    Aggregates all BoxScore objects associated
    with a Team and calculates cumulative
    performance metrics.

    Features
    ----------
    - Win/Loss Record
    - Win Percentage
    - Total Points
    - Offensive Rating
    - Defensive Rating
    - Net Rating
    - Dean Oliver's Four Factors
    - Team Comparisons
    - Visualization

    Examples
    --------
    >>> season = SeasonStats(lakers)
    >>> season.season_net_rating()
    6.2
    """

    def __init__(self, team):
        """
        Initialize season statistics.

        Parameters
        ----------
        team : Team
            Team object containing season game data.
        """
        self.team = team

    def season_record(self):
        """
        Calculate season win-loss record.

        Returns
        -------
        tuple[int, int]
            (wins, losses)
        """
        wins = sum(1 for game in self.team.games
                   if game.points_scored > game.points_allowed)
        losses = sum(1 for game in self.team.games
                     if game.points_scored < game.points_allowed)
        return wins, losses

    def season_win_percentage(self):
        """
        Calculate season win percentage.

        Returns
        -------
        str
            Win percentage formatted as a string.

        Example
        -------
        '68.29%'
        """
        wins, losses = self.season_record()
        total = wins + losses
        return f"{wins / total * 100:.2f}%"

    def total_points(self):
        """
        Calculate total season points scored.

        Returns
        -------
        int
            Total season points.
        """
        return sum(game.points_scored for game in self.team.games)

    def total_points_allowed(self):
        """
        Calculate total season points allowed.

        Returns
        -------
        int
            Total season points allowed.
        """
        return sum(game.points_allowed for game in self.team.games)

    def total_possessions(self):
        """
        Calculate total season possessions.

        Returns
        -------
        float
            Total season possessions.
        """
        return sum(game.estimated_possessions for game in self.team.games)

    def season_offensive_rating(self):
        """
        Calculate offensive rating for the entire season combined.

        Returns
        -------
        float
            Season offensive rating.
        """
        return 100 * (self.total_points() / self.total_possessions() if self.total_possessions() > 0 else 0)

    def season_defensive_rating(self):
        """
        Calculate defensive rating for the entire season combined.

        Returns
        -------
        float
            Season defensive rating.
        """
        return 100 * (self.total_points_allowed() / self.total_possessions() if self.total_possessions() > 0 else 0)

    def season_net_rating(self):
        """
        Calculate net rating for the entire season combined (offensive rating minus defensive rating).

        Returns
        -------
        float
            Season net rating.
        """
        return self.season_offensive_rating() - self.season_defensive_rating()

    def season_four_factors(self):
        """
        Calculate season-level Dean Oliver Four Factors.

        Aggregates statistical totals across all games
        before computing each factor.

        Returns
        -------
        tuple[float, float, float, float]
            (
            eFG%,
            TOV%,
            ORB%,
            FT Rate
            )
        """
        fga = sum(game.field_goals_attempted for game in self.team.games)
        fgm = sum(game.field_goals_made for game in self.team.games)
        three_pm = sum(game.three_point_made for game in self.team.games)
        tov = sum(game.turnovers for game in self.team.games)
        fta = sum(game.free_throws_attempted for game in self.team.games)
        oreb = sum(game.offensive_rebounds for game in self.team.games)
        opp_dreb = sum(
            game.defensive_rebounds_allowed for game in self.team.games)

        eFG_percentage = ((fgm + 0.5 * three_pm) / fga) * 100 \
            if fga > 0 \
            else 0  # eFG% approximation
        TOV_percentage = (tov / (fga + 0.44 * fta + tov)) * 100 \
            if (fga + 0.44 * fta + tov) > 0 \
            else 0  # TOV%
        ORB_percentage = (oreb / (oreb + opp_dreb)) * 100 \
            if (oreb + opp_dreb) > 0 \
            else 0  # ORB%
        FT_rate = (fta / fga) * 100 \
            if fga > 0 \
            else 0  # FT Rate

        return eFG_percentage, TOV_percentage, ORB_percentage, FT_rate

    def plot_four_factors(self):
        """
        Plots the Four Factors for the team.

        Generates a bar chart showing the team's Four Factors: eFG%, TOV%, ORB%, and FT Rate.

        Returns
        -------
        None
        """
        efg, tov, orb, ft = self.season_four_factors()
        labels = ['eFG%', 'TOV%', 'ORB%', 'FT Rate']
        values = [efg, tov, orb, ft]
        plt.bar(labels, values)
        plt.title(f"Four Factors for {self.team.team_name}")
        plt.show()

    def plot_net_rating(self):
        """
        Plots the team's Offensive, Defensive, and Net Ratings.

        Generates a bar chart showing the team's Offensive Rating, Defensive Rating, and Net Rating.

        Returns
        -------
        None
        """
        plt.bar(['Offensive', 'Defensive', 'Net'], [
                self.season_offensive_rating(), self.season_defensive_rating(), self.season_net_rating()])
        plt.title(f"Ratings for {self.team.team_name}")
        plt.show()

    def compare(self, other_team_season):
        """
        Compares the team's season statistics with another team's season statistics.
        Prints the comparison of Net Rating and Four Factors for both teams.

        Parameters
        ----------
        other_team_season : SeasonStats 
            The other team's season statistics to compare with.

        Returns
        -------
        None
        """
        print(
            f"Comparing {self.team.team_name} ({self.team.season}) vs {other_team_season.team.team_name} ({other_team_season.team.season})")
        print(
            f"Offensive Rating: {self.season_offensive_rating():.2f} vs {other_team_season.season_offensive_rating():.2f}")
        print(
            f"Defensive Rating: {self.season_defensive_rating():.2f} vs {other_team_season.season_defensive_rating():.2f}")
        print(
            f"Net Rating: {self.season_net_rating():.2f} vs {other_team_season.season_net_rating():.2f}")
        team_factors = self.season_four_factors()
        other_team_factors = other_team_season.season_four_factors()
        print(
            f"Four Factors: eFG%: {team_factors[0]:.2f}, TOV%: {team_factors[1]:.2f}, ORB%: {team_factors[2]:.2f}, FT Rate: {team_factors[3]:.2f}")
        print(
            f"vs eFG%: {other_team_factors[0]:.2f}, TOV%: {other_team_factors[1]:.2f}, ORB%: {other_team_factors[2]:.2f}, FT Rate: {other_team_factors[3]:.2f}")
        return None


class Team:
    """
    Represents an NBA team and season dataset.

    A Team object loads all available games for the
    specified NBA season from nba_api and stores them
    as BoxScore objects.

    Responsibilities
    ----------------
    - Retrieve team information
    - Load season game logs
    - Retrieve opponent statistics
    - Store games
    - Search games

    Attributes
    ----------
    id : int
        NBA team identifier.

    team_name : str
        Full team name.

    season : str
        NBA season.

    games : list[BoxScore]
        All loaded games.

    Examples
    --------
    >>> lakers = Team("Los Angeles Lakers", "2024-25")
    >>> len(lakers.games)
    82
    """

    def __init__(self, full_name, season):
        """
        Initialize a Team object.

        Loads all available games for the specified season
        from nba_api and stores them as BoxScore objects.

        Parameters
        ----------
        full_name : str
            Full NBA team name.

        season : str
            NBA season string.

        Examples
        --------
        >>> lakers = Team("Los Angeles Lakers", "2024-25")

        >>> len(lakers.games)
        82
        """
        self.id = teams.find_teams_by_full_name(full_name)[0]['id']
        self.team_name = full_name
        self.games = []
        self.season = season
        self._load_games()

    def add_game(self, box_score):
        """
        Adds a game to the team's list of games.

        Parameters
        ----------
        box_score : BoxScore
            The game to add to the team's list.

        Returns
        -------
        None
        """
        self.games.append(box_score)

    def _get_opponent_game_data(self, game):
        """
        Retrieve opponent statistics for a game.

        TeamGameLog contains only team data. This method
        loads the opponent's game log and extracts statistics
        associated with the same Game_ID.

        Populated Statistics
        --------------------
        - points_allowed
        - defensive_rebounds_allowed
        - offensive_rebounds_allowed

        Parameters
        ----------
        game : BoxScore
            Game requiring opponent data.

        Returns
        -------
        None

        Raises
        ------
        ValueError
            If opponent data cannot be located.
        """
        if not hasattr(self, 'opponent_cache'):
            self.opponent_cache = {}
        if game.opponent not in self.opponent_cache:

            gamelog2 = teamgamelog.TeamGameLog(
                team_id=teams.find_team_by_abbreviation(game.opponent)['id'],
                season=self.season
            )
            self.opponent_cache[game.opponent] = gamelog2.get_data_frames()[0]

        df2 = self.opponent_cache[game.opponent]
        if df2.empty:
            raise ValueError(
                f"No game data found for {game.opponent} in {self.season}"
            )

        game.points_allowed = df2[df2["Game_ID"]
                                  == game.game_id]["PTS"].values[0]
        game.defensive_rebounds_allowed = df2[df2["Game_ID"]
                                              == game.game_id]["DREB"].values[0]
        game.offensive_rebounds_allowed = df2[df2["Game_ID"]
                                              == game.game_id]["OREB"].values[0]

    def _load_games(self):
        """
        Load all games for the selected season.

        Workflow
        --------
        1. Retrieve TeamGameLog.
        2. Create BoxScore objects.
        3. Calculate estimated possessions.
        4. Retrieve opponent information.
        5. Store games.

        Returns
        -------
        None

        Raises
        ------
        ValueError
            Missing data.

        IndexError
            Unexpected API format.

        Exception
            Any unrecoverable loading error.
        """
        try:
            gamelog = teamgamelog.TeamGameLog(
                team_id=self.id,
                season=self.season
            )

            df = gamelog.get_data_frames()[0]

            if df.empty:
                raise ValueError(
                    f"No game data found for {self.team_name} in {self.season}"
                )

            self.games.clear()

            for _, row in df.iterrows():

                # We don't have opponent points from TeamGameLog just yet,
                # so use a placeholder for now

                game = BoxScore(
                    team=self.team_name,
                    # gets the opponents abbreviation from the matchup string
                    opponent=row["MATCHUP"].split()[-1],
                    points_scored=row["PTS"],
                    points_allowed=0,
                    field_goals_attempted=row["FGA"],
                    field_goals_made=row["FGM"],
                    three_point_attempted=row["FG3A"],
                    three_point_made=row["FG3M"],
                    free_throws_attempted=row["FTA"],
                    free_throws_made=row["FTM"],
                    turnovers=row["TOV"],
                    offensive_rebounds=row["OREB"],
                    defensive_rebounds=row["DREB"]
                )

                game.game_id = row["Game_ID"]
                game.estimated_possessions = game.possessions()

                self._get_opponent_game_data(game)

                self.add_game(game)

            print(f"Loaded {len(self.games)} games for {self.team_name}")

        except ValueError as e:
            print(f"Data Error: {e}")

        except IndexError:
            print("Unexpected API response format.")

        except Exception as e:
            print(f"Error loading games: {e}")

    def get_game_id(self, opponent_abbreviation):
        """
        Retrieve game IDs against a specific opponent.

        Parameters
        ----------
        opponent_abbreviation : str
            Team abbreviation.

        Returns
        -------
        list[int] | None
            List of matching Game_ID values or
            None if no games are found.

        Example
        --------
        >>> lakers.get_game_id("BOS")
        ['0022300123', '0022300456']
        """
        game_ids = []
        for game in self.games:
            if game.opponent == opponent_abbreviation:
                game_ids.append(game.game_id)
        return game_ids if game_ids else None

    def get_game(self, game_id):
        """
        Retrieve a BoxScore by Game_ID.

        Parameters
        ----------
        game_id : int | str
            NBA Game_ID

        Returns
        -------
        BoxScore | None
            Matching game if found,
            otherwise None.

        Example
        --------
        >>> lakers.get_game("0022300123")
        <BoxScore>

        >>> lakers.get_game("99999999")
        None
        """
        for game in self.games:
            if game.game_id == game_id:
                return game
        return None
