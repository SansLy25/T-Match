from dataclasses import dataclass
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.user.entities.transaction import Transaction
from src.infrastructure.persistence.postgres.models.transaction import TransactionModel

@dataclass(kw_only=True)
class TransactionRepository:
    session: AsyncSession

    async def get_by_user_bank_id(self, user_bank_id: str) -> list[Transaction]:
        stmt = select(TransactionModel).where(TransactionModel.user_bank_id == user_bank_id)
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        return [
            Transaction(
                id=model.id,
                user_bank_id=model.user_bank_id,
                date=model.date,
                merchant_type_code=model.merchant_type_code,
                merchant_name=model.merchant_name,
                category_name=model.category_name,
            )
            for model in models
        ]
