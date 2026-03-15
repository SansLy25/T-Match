from dishka import Provider, Scope, provide

from src.application.commands.interaction.block_user.handler import BlockUserUsecase
from src.application.commands.interaction.common import InteractionActionExecutor
from src.application.commands.interaction.dislike_user.handler import DislikeUserUsecase
from src.application.commands.interaction.like_user.handler import LikeUserUsecase
from src.application.interfaces.push_notification_service import PushNotificationService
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
    def provide_interaction_action_executor(
        self,
        uow: SqlAlchemyUnitOfWork,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        push_notification_service: PushNotificationService,
        settings: Settings,
    ) -> InteractionActionExecutor:
        return InteractionActionExecutor(
            uow=uow,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            push_notification_service=push_notification_service,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide(scope=Scope.REQUEST)
    def provide_like_user_usecase(self, executor: InteractionActionExecutor) -> LikeUserUsecase:
        return LikeUserUsecase(executor)

    @provide(scope=Scope.REQUEST)
    def provide_dislike_user_usecase(self, executor: InteractionActionExecutor) -> DislikeUserUsecase:
        return DislikeUserUsecase(executor)

    @provide(scope=Scope.REQUEST)
    def provide_block_user_usecase(self, executor: InteractionActionExecutor) -> BlockUserUsecase:
        return BlockUserUsecase(executor)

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
