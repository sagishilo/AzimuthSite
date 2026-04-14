from typing import List

from watchfiles import awatch

from model.exceptions import CustomExceptions
from model.favorite_role import FavoriteRole
from model.favorite_role_request import FavoriteRoleRequest
from model.favorite_role_response import FavoriteRoleResponse
from repository import favorite_role_repository
from repository.database import database
from service import user_service, role_service

ex = CustomExceptions()


async def get_by_id(fav_id: int) -> FavoriteRoleResponse:
    fav = await favorite_role_repository.get_by_id(fav_id)
    if not fav:
        raise ex.fav_not_found_exception()
    return fav


async def get_all() -> List[FavoriteRole]:
    return await favorite_role_repository.get_all()


async def get_by_user_id(user_id: int) -> List[FavoriteRoleResponse]:
    user= await user_service.get_by_id(user_id)
    if not user:
        raise ex.user_not_found_exception()
    return await favorite_role_repository.get_by_user_id(user_id)



async def add_to_favorites(favorite_role: FavoriteRoleRequest) -> int:
    already_exists = await favorite_role_repository.is_favorite(
        favorite_role.user_id,
        favorite_role.role_id
    )
    if already_exists:
        raise ex.bad_request_exception("Role already in favorites")
    role= await role_service.get_by_id(favorite_role.role_id)
    if not role:
        raise ex.role_not_found_exception()
    user= await user_service.get_by_id(favorite_role.user_id)
    if not user:
        raise ex.user_not_found_exception()
    async with database.transaction():
        return await favorite_role_repository.create_favorite(favorite_role)


async def remove_favorite_by_user_and_role(user_id: int, role_id: int) -> str:
    exists = await favorite_role_repository.is_favorite(user_id, role_id)
    if not exists:
        raise ex.fav_not_found_exception()
    await favorite_role_repository.delete_favorite(user_id, role_id)
    return f"Role {role_id} removed from user {user_id} favorites"


async def delete_favorite_by_id(fav_id: int) -> int:
    fav = await favorite_role_repository.get_by_id(fav_id)
    if not fav:
        raise ex.fav_not_found_exception()

    await favorite_role_repository.delete_by_id(fav_id)
    return fav_id


async def role_deleted(role_id: int) -> int:
    return await favorite_role_repository.role_deleted(role_id)


async def check_is_favorite(user_id: int, role_id: int) -> bool:
    return await favorite_role_repository.is_favorite(user_id, role_id)