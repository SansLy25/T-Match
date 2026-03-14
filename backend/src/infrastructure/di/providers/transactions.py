import sqlalchemy.ext.asyncio
from dishka import Provider, Scope, provide

from src.application.interfaces.transaction_provider import TransactionProvider
from src.infrastructure.integrations.transactions.db_provider import DBTransactionProvider
from src.infrastructure.persistence.postgres.repositories.transaction import TransactionRepository


class TransactionIntegrationProvider(Provider):
    # App scope ensures single repository setup but since it needs db session which is maybe request-scoped,
    # let's set scope to REQUEST.
    scope = Scope.REQUEST

    @provide
    def provide_transaction_repo(self, session: sqlalchemy.ext.asyncio.AsyncSession) -> TransactionRepository:
        return TransactionRepository(session=session)

    @provide
    def provide_transaction_integration(self, repo: TransactionRepository) -> TransactionProvider:
        return DBTransactionProvider(repo=repo)
