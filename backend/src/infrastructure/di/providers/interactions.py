from dishka import Provider, Scope, provide

from src.application.commands.interaction.block_user.handler import BlockUserUsecase
from src.application.commands.interaction.dislike_user.handler import DislikeUserUsecase
from src.application.commands.interaction.like_user.handler import LikeUserUsecase
from src.application.commands.interaction.report_user.handler import ReportUserUsecase
from src.application.commands.interaction.unblock_user.handler import UnblockUserUsecase
from src.application.queries.interaction.list_incoming_likes.handler import (
    ListIncomingLikesUsecase,
)
from src.application.queries.interaction.list_incoming_likes.interface import (
    ListIncomingLikesQueryHandlerInterface,
)
from src.application.interfaces.ml_service import MLService
from src.application.interfaces.push_notification_service import PushNotificationService
from src.domain.interaction.services import (
    AuditEventService,
    BlockActionService,
    DislikeActionService,
    InteractionPolicyService,
    LikeActionService,
    ReportSafetyService,
    UnblockActionService,
)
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

    @provide(scope=Scope.APP)
    def provide_audit_event_service(self) -> AuditEventService:
        return AuditEventService()

    @provide(scope=Scope.APP)
    def provide_like_action_service(self) -> LikeActionService:
        return LikeActionService()

    @provide(scope=Scope.APP)
    def provide_dislike_action_service(self) -> DislikeActionService:
        return DislikeActionService()

    @provide(scope=Scope.APP)
    def provide_block_action_service(self) -> BlockActionService:
        return BlockActionService()

    @provide(scope=Scope.APP)
    def provide_unblock_action_service(self) -> UnblockActionService:
        return UnblockActionService()

    @provide(scope=Scope.REQUEST)
    def provide_like_user_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        ml_service: MLService,
        audit_event_service: AuditEventService,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        like_action_service: LikeActionService,
        push_notification_service: PushNotificationService,
        settings: Settings,
    ) -> LikeUserUsecase:
        return LikeUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=audit_event_service,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            like_action_service=like_action_service,
            push_notification_service=push_notification_service,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide(scope=Scope.REQUEST)
    def provide_dislike_user_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        ml_service: MLService,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        dislike_action_service: DislikeActionService,
        settings: Settings,
    ) -> DislikeUserUsecase:
        return DislikeUserUsecase(
            uow=uow,
            ml_service=ml_service,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            dislike_action_service=dislike_action_service,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide(scope=Scope.REQUEST)
    def provide_block_user_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        ml_service: MLService,
        audit_event_service: AuditEventService,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        block_action_service: BlockActionService,
        settings: Settings,
    ) -> BlockUserUsecase:
        return BlockUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=audit_event_service,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            block_action_service=block_action_service,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide(scope=Scope.REQUEST)
    def provide_report_user_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        ml_service: MLService,
        audit_event_service: AuditEventService,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        settings: Settings,
    ) -> ReportUserUsecase:
        return ReportUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=audit_event_service,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide(scope=Scope.REQUEST)
    def provide_unblock_user_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        ml_service: MLService,
        audit_event_service: AuditEventService,
        interaction_policy: InteractionPolicyService,
        report_safety: ReportSafetyService,
        unblock_action_service: UnblockActionService,
        settings: Settings,
    ) -> UnblockUserUsecase:
        return UnblockUserUsecase(
            uow=uow,
            ml_service=ml_service,
            audit_event_service=audit_event_service,
            interaction_policy=interaction_policy,
            report_safety=report_safety,
            unblock_action_service=unblock_action_service,
            restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            restriction_window_minutes=settings.REPORT_RESTRICTION_WINDOW_MINUTES,
        )

    @provide(scope=Scope.REQUEST)
    def provide_list_incoming_likes_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        query_handler: ListIncomingLikesQueryHandlerInterface,
    ) -> ListIncomingLikesUsecase:
        return ListIncomingLikesUsecase(
            uow=uow,
            query_handler=query_handler,
        )
