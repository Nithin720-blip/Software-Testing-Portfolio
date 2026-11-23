from typing import List, Dict
from sqlalchemy.orm import Session
from app.config import settings
from app.models.tournament import Tournament
from app.models.team import Team
from app.models.match import Match, MatchStatus
from app.models.scorecard import Innings
from app.schemas.standings_schema import TournamentStandingsOut, TeamStandingOut

class StandingsCalculator:
    """
    Dynamically computes the Tournament Standings and Net Run Rate (NRR)
    exclusively from completed match records. Eliminates redundant points tables.
    """

    @classmethod
    def get_standings(cls, db: Session, tournament_id: int) -> TournamentStandingsOut:
        tournament = db.query(Tournament).filter_by(id=tournament_id).first()
        if not tournament:
            return TournamentStandingsOut(tournament_id=tournament_id, tournament_name="Unknown", standings=[])

        teams = db.query(Team).filter_by(tournament_id=tournament_id).all()
        table: Dict[int, dict] = {}
        for t in teams:
            table[t.id] = {
                "team_id": t.id,
                "team_name": t.name,
                "short_code": t.short_code,
                "played": 0,
                "won": 0,
                "lost": 0,
                "tied": 0,
                "no_result": 0,
                "points": 0,
                "runs_scored": 0,
                "balls_faced": 0,
                "runs_conceded": 0,
                "balls_bowled": 0,
            }

        # Query all concluded matches in this tournament
        matches = db.query(Match).filter(
            Match.tournament_id == tournament_id,
            Match.status.in_([MatchStatus.COMPLETED, MatchStatus.TIED, MatchStatus.ABANDONED])
        ).all()

        for m in matches:
            if m.team_a_id not in table or m.team_b_id not in table:
                continue

            if m.status == MatchStatus.ABANDONED:
                table[m.team_a_id]["played"] += 1
                table[m.team_b_id]["played"] += 1
                table[m.team_a_id]["no_result"] += 1
                table[m.team_b_id]["no_result"] += 1
                table[m.team_a_id]["points"] += 1
                table[m.team_b_id]["points"] += 1
                continue

            if m.status == MatchStatus.TIED:
                table[m.team_a_id]["played"] += 1
                table[m.team_b_id]["played"] += 1
                table[m.team_a_id]["tied"] += 1
                table[m.team_b_id]["tied"] += 1
                table[m.team_a_id]["points"] += 1
                table[m.team_b_id]["points"] += 1
            elif m.status == MatchStatus.COMPLETED and m.winner_team_id:
                loser_id = m.team_b_id if m.winner_team_id == m.team_a_id else m.team_a_id
                table[m.winner_team_id]["played"] += 1
                table[loser_id]["played"] += 1
                table[m.winner_team_id]["won"] += 1
                table[loser_id]["lost"] += 1
                table[m.winner_team_id]["points"] += 2

            # Aggregate Runs & Balls for Net Run Rate (NRR)
            innings_list = db.query(Innings).filter_by(match_id=m.id).all()
            for inn in innings_list:
                bat_id = inn.batting_team_id
                bowl_id = inn.bowling_team_id
                if bat_id in table and bowl_id in table:
                    # ICC T20 Rule: If a team is bowled out (10 wickets), full quota of 120 balls is counted
                    balls_faced_for_nrr = settings.T20_MAX_LEGAL_BALLS if inn.wickets >= settings.T20_MAX_WICKETS else inn.legal_balls_bowled
                    balls_bowled_for_nrr = balls_faced_for_nrr

                    table[bat_id]["runs_scored"] += inn.total_runs
                    table[bat_id]["balls_faced"] += balls_faced_for_nrr

                    table[bowl_id]["runs_conceded"] += inn.total_runs
                    table[bowl_id]["balls_bowled"] += balls_bowled_for_nrr

        # Compute NRR and format records
        standings_list = []
        for team_id, data in table.items():
            overs_faced = data["balls_faced"] / 6.0
            overs_bowled = data["balls_bowled"] / 6.0

            run_rate_for = (data["runs_scored"] / overs_faced) if overs_faced > 0 else 0.0
            run_rate_against = (data["runs_conceded"] / overs_bowled) if overs_bowled > 0 else 0.0
            nrr = round(run_rate_for - run_rate_against, 3)

            standings_list.append({
                "team_id": team_id,
                "team_name": data["team_name"],
                "short_code": data["short_code"],
                "played": data["played"],
                "won": data["won"],
                "lost": data["lost"],
                "tied": data["tied"],
                "no_result": data["no_result"],
                "points": data["points"],
                "net_run_rate": nrr
            })

        # Official T20 sorting hierarchy: Points (desc) -> Wins (desc) -> NRR (desc)
        standings_list.sort(key=lambda x: (x["points"], x["won"], x["net_run_rate"]), reverse=True)

        ranked_output = [
            TeamStandingOut(
                rank=idx + 1,
                team_id=item["team_id"],
                team_name=item["team_name"],
                short_code=item["short_code"],
                played=item["played"],
                won=item["won"],
                lost=item["lost"],
                tied=item["tied"],
                no_result=item["no_result"],
                points=item["points"],
                net_run_rate=item["net_run_rate"]
            )
            for idx, item in enumerate(standings_list)
        ]

        return TournamentStandingsOut(
            tournament_id=tournament.id,
            tournament_name=tournament.name,
            standings=ranked_output
        )
