from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.interfaces.transaction_provider import TransactionProvider
from src.infrastructure.integrations.transactions.db_provider import DBTransactionProvider
from src.infrastructure.persistence.postgres.repositories.transaction import TransactionRepository


class TransactionIntegrationProvider(Provider):
    scope = Scope.REQUEST

    @provide
    def provide_transaction_integration(self, session: AsyncSession) -> TransactionProvider:
        return DBTransactionProvider(repo=TransactionRepository(session=session))
