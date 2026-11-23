from fastapi import HTTPException, status
from app.models.match import Match, MatchStatus

# Valid State Transitions for T20 Cricket Match Lifecycle
ALLOWED_TRANSITIONS = {
    MatchStatus.SCHEDULED: [MatchStatus.LINEUP_SUBMITTED, MatchStatus.ABANDONED],
    MatchStatus.LINEUP_SUBMITTED: [MatchStatus.TOSS_DONE, MatchStatus.ABANDONED],
    MatchStatus.TOSS_DONE: [MatchStatus.INNINGS_1, MatchStatus.ABANDONED],
    MatchStatus.INNINGS_1: [MatchStatus.INNINGS_BREAK, MatchStatus.ABANDONED],
    MatchStatus.INNINGS_BREAK: [MatchStatus.INNINGS_2, MatchStatus.ABANDONED],
    MatchStatus.INNINGS_2: [MatchStatus.COMPLETED, MatchStatus.TIED, MatchStatus.ABANDONED],
    MatchStatus.COMPLETED: [],
    MatchStatus.TIED: [],
    MatchStatus.ABANDONED: [],
}

class MatchStateMachine:
    """Enforces formal state transitions and validates operational legality."""

    @staticmethod
    def transition(match: Match, target_status: MatchStatus, reason: str = "") -> Match:
        current_status = match.status
        allowed = ALLOWED_TRANSITIONS.get(current_status, [])

        if target_status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Illegal State Transition: Cannot transition match from '{current_status.value}' "
                    f"to '{target_status.value}'. Allowed transitions: {[s.value for s in allowed]}."
                )
            )

        match.status = target_status
        if reason:
            match.result_description = reason
        return match

    @staticmethod
    def assert_status(match: Match, expected_status: MatchStatus, action_name: str):
        if match.status != expected_status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Action '{action_name}' requires match to be in state '{expected_status.value}', but currently '{match.status.value}'."
            )
