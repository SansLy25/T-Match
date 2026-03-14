from collections.abc import AsyncGenerator

import aiohttp
from dishka import Provider, Scope, provide

from src.application.commands.recommendation.get_feed.handler import GetFeedUsecase
from src.domain.interaction.services import InteractionPolicyService
from src.domain.recommendation.interfaces.ml_service import MLService
from src.infrastructure.config.settings import Settings
from src.infrastructure.integrations.ml.service import AiohttpMLService
from src.infrastructure.persistence.postgres.uow import SqlAlchemyUnitOfWork


class MLServiceProvider(Provider):
    scope = Scope.APP

    @provide
    async def provide_aiohttp_session(self) -> AsyncGenerator[aiohttp.ClientSession, None]:
        async with aiohttp.ClientSession() as session:
            yield session

    @provide
    def provide_ml_service(self, settings: Settings, session: aiohttp.ClientSession) -> MLService:
        return AiohttpMLService(
            base_url=settings.ML_SERVICE_URL,
            session=session,
            register_user_path=settings.ML_REGISTER_USER_PATH,
            ingest_path=settings.ML_INGEST_PATH,
            recommendations_path=settings.ML_RECOMMENDATIONS_PATH,
            request_timeout_seconds=settings.ML_REQUEST_TIMEOUT_SECONDS,
            photo_base_url=settings.ML_PHOTO_BASE_URL,
        )


class RecommendationUseCaseProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def provide_get_feed_usecase(
        self,
        uow: SqlAlchemyUnitOfWork,
        ml_service: MLService,
        interaction_policy: InteractionPolicyService,
        settings: Settings,
    ) -> GetFeedUsecase:
        return GetFeedUsecase(
            uow=uow,
            ml_service=ml_service,
            interaction_policy=interaction_policy,
            feed_size=settings.RECOMMENDATIONS_FEED_SIZE,
            ml_top_k=settings.RECOMMENDATIONS_ML_TOP_K,
            report_restriction_threshold=settings.REPORT_RESTRICTION_THRESHOLD,
            report_restriction_window_hours=settings.REPORT_RESTRICTION_WINDOW_HOURS,
        )
