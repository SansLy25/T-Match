from dishka import Provider, Scope, provide

from src.application.interfaces.transaction_provider import TransactionProvider
from src.infrastructure.config.settings import PATH
from src.infrastructure.integrations.transactions.csv_provider import CsvTransactionProvider


class TransactionIntegrationProvider(Provider):
    scope = Scope.APP

    @provide
    def provide_transaction_integration(self) -> TransactionProvider:
        return CsvTransactionProvider(csv_path=PATH / "backend" / "transaction.csv")
