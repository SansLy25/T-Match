from src.domain.interaction.exceptions import InvalidInteractionError


class InteractionPolicyService:
    def ensure_target_was_seen(
        self,
        *,
        target_in_bank_id: str,
        seen_in_bank_ids: set[str],
    ) -> None:
        if target_in_bank_id in seen_in_bank_ids:
            return

        msg = "User can interact only with a profile that was already shown in the feed"
        raise InvalidInteractionError(msg)
