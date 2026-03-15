import pytest

from src.application.commands.user.update_profile.dto import UpdateProfileInput
from src.application.commands.user.update_profile.handler import UpdateProfileUsecase
from tests.unit.application.fixtures import make_user, mock_uow

pytestmark = pytest.mark.asyncio


class TestUpdateProfileUsecase:
    async def test_updates_android_push_token_via_profile_patch(self) -> None:
        user = make_user()
        uow = mock_uow()
        uow.users.get_by_id.return_value = user

        usecase = UpdateProfileUsecase(uow=uow)
        result = await usecase.execute(
            UpdateProfileInput(
                user_id=user.id,
                android_push_token="fcm-token",
                update_android_push_token=True,
            )
        )

        assert user.android_push_token == "fcm-token"
        assert result.user_id == str(user.id.value)
        uow.users.update.assert_called_once_with(user)
        uow.commit.assert_called_once()
