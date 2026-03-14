from dishka import Provider, Scope, provide

from src.application.commands.interaction.record_action.handler import RecordUserActionUsecase
from src.application.commands.interaction.report_user.handler import ReportUserUsecase
from src.domain.interaction.services import InteractionPolicyService
from src.infrastructure.config.settings import Settings
from src.infrastructure.persistence.postgres.uow import SqlAlchemyUnitOfWork


class InteractionUseCaseProvider(Provider):
    scope = Scope.REQUEST

    @provide(scope=Scope.APP)
    def provide_interaction_policy(self) -> InteractionPolicyService:
        return InteractionPolicyService()

    @provide(scope=Scope.REQUEST)
    def provide_record_user_action_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        interaction_policy: InteractionPolicyService,
        settings: Settings,
    ) -> RecordUserActionUsecase:
        return RecordUserActionUsecase(
            uow=uow,
            interaction_policy=interaction_policy,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_hours=settings.REPORT_RESTRICTION_WINDOW_HOURS,
        )

    @provide(scope=Scope.REQUEST)
    def provide_report_user_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        interaction_policy: InteractionPolicyService,
        settings: Settings,
    ) -> ReportUserUsecase:
        return ReportUserUsecase(
            uow=uow,
            interaction_policy=interaction_policy,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_hours=settings.REPORT_RESTRICTION_WINDOW_HOURS,
        )
