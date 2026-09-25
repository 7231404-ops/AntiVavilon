from .policy import (
    TelegramAction,
    TelegramPolicyViolation,
    authorize_action,
)


class TelegramDispatcher:
    """
    Pure policy dispatcher.

    No database writes.
    No PAID transition.
    No GOLD transition.
    No ACT generation.
    """

    def dispatch(self, action: TelegramAction) -> dict:
        try:
            result = authorize_action(action)

            return {
                "accepted": True,
                "action": action.value,
                "result": result,
            }

        except TelegramPolicyViolation as exc:
            return {
                "accepted": False,
                "action": action.value,
                "result": "BLOCKED",
                "reason": str(exc),
            }
