from dishka import Provider, Scope, provide

from src.application.interfaces.push_notification_service import PushNotificationService
from src.application.commands.interaction.record_action.handler import RecordUserActionUsecase
from src.application.commands.interaction.report_user.handler import ReportUserUsecase
from src.domain.interaction.services import InteractionPolicyService, ReportSafetyService
from src.infrastructure.config.settings import Settings
from src.infrastructure.persistence.postgres.uow import SqlAlchemyUnitOfWork


class InteractionUseCaseProvider(Provider):
    scope = Scope.REQUEST

    @provide(scope=Scope.APP)
    def provide_interaction_policy(self) -> InteractionPolicyService:
        return InteractionPolicyService()

    @provide(scope=Scope.APP)
    def provide_report_safety(self) -> ReportSafetyService:
        return ReportSafetyService()

    @provide(scope=Scope.REQUEST)
    def provide_record_user_action_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        push_notification_service: PushNotificationService,
        settings: Settings,
    ) -> RecordUserActionUsecase:
        return RecordUserActionUsecase(
            uow=uow,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            push_notification_service=push_notification_service,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide(scope=Scope.REQUEST)
    def provide_report_user_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        settings: Settings,
    ) -> ReportUserUsecase:
        return ReportUserUsecase(
            uow=uow,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )
