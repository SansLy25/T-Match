from src.domain.interaction.exceptions import InvalidInteractionError, UserInteractionRestrictedError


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

    def is_restricted_by_reports(
        self,
        *,
        unique_reporters_count: int,
        threshold: int,
    ) -> bool:
        return threshold > 0 and unique_reporters_count >= threshold

    def ensure_user_can_interact(
        self,
        *,
        unique_reporters_count: int,
        threshold: int,
    ) -> None:
        if self.is_restricted_by_reports(
            unique_reporters_count=unique_reporters_count,
            threshold=threshold,
        ):
            msg = "User is temporarily restricted because of recent reports"
            raise UserInteractionRestrictedError(msg)
