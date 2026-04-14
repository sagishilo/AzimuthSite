from typing import Optional, List
import json
from databases.interfaces import Record

from model.favorite_role import FavoriteRole
from model.favorite_role_request import FavoriteRoleRequest
from model.favorite_role_response import FavoriteRoleResponse
from model.role_response import RoleResponse

from repository import cache_repository
from repository.database import database

TABLE_NAME = "favorites_roles"
ALL_CACHE_KEY = "all_favorites"
USER_CACHE_PREFIX = "favorites_user_"


# =========================
# SHARED QUERY (NO DUPLICATION)
# =========================
BASE_JOIN_QUERY = f"""
    SELECT 
        f.id,
        f.user_id,
        r.id AS role_id,
        r.role_name,
        r.info,
        r.min_profile,
        r.close_base,
        r.combat_role,
        r.location,
        r.role_image_url
    FROM {TABLE_NAME} f
    JOIN role r ON f.role_id = r.id
"""


# =========================
# MAPPERS
# =========================
def map_row_to_favorite(row: Record) -> FavoriteRole:
    return FavoriteRole(
        id=row["id"],
        user_id=row["user_id"],
        role_id=row["role_id"]
    )


def map_row_to_favorite_with_role(row: Record) -> FavoriteRoleResponse:
    return FavoriteRoleResponse(
        id=row["id"],
        user_id=row["user_id"],
        role=RoleResponse(
            id=row["role_id"],
            role_name=row["role_name"],
            info=row["info"],
            min_profile=row["min_profile"],
            close_base=row["close_base"],
            combat_role=row["combat_role"],
            location=row["location"],
            role_image_url=row["role_image_url"],
        )
    )


# =========================
# GET BY ID
# =========================
async def get_by_id(fav_id: int) -> Optional[FavoriteRoleResponse]:
    cache_key = f"favorite_{fav_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return FavoriteRoleResponse.model_validate(data)

    query = BASE_JOIN_QUERY + " WHERE f.id = :fav_id"

    row = await database.fetch_one(query, {"fav_id": fav_id})
    if not row:
        return None

    result = map_row_to_favorite_with_role(row)

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps(result.model_dump(mode="json"))
    )

    return result


# =========================
# GET ALL (simple)
# =========================
async def get_all() -> List[FavoriteRole]:
    if cache_repository.is_key_exists(ALL_CACHE_KEY):
        data = json.loads(cache_repository.get_cache_entity(ALL_CACHE_KEY))
        return [FavoriteRole.model_validate(item) for item in data]

    query = f"SELECT id, user_id, role_id FROM {TABLE_NAME}"

    rows = await database.fetch_all(query)
    results = [map_row_to_favorite(row) for row in rows]

    cache_repository.create_cache_entity(
        ALL_CACHE_KEY,
        json.dumps([r.model_dump(mode="json") for r in results])
    )

    return results


# =========================
# GET BY USER (simple)
# =========================
async def get_by_user_id(user_id: int) -> List[FavoriteRoleResponse]:
    cache_key = f"{USER_CACHE_PREFIX}{user_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return [FavoriteRoleResponse.model_validate(item) for item in data]

    query = BASE_JOIN_QUERY + " WHERE f.user_id = :user_id"
    rows = await database.fetch_all(query, {"user_id": user_id})
    results = [map_row_to_favorite_with_role(row) for row in rows]

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps([r.model_dump(mode="json") for r in results])
    )
    return results


# =========================
# GET FULL BY USER (same as above - kept for API clarity)
# =========================
async def get_full_by_user_id(user_id: int) -> List[FavoriteRoleResponse]:
    return await get_by_user_id(user_id)


# =========================
# CREATE
# =========================
async def create_favorite(fav: FavoriteRoleRequest) -> int:
    query = f"""
        INSERT INTO {TABLE_NAME}
        (user_id, role_id)
        VALUES (:user_id, :role_id)
    """

    await database.execute(query, fav.model_dump())
    row = await database.fetch_one("SELECT LAST_INSERT_ID() AS id")

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"{USER_CACHE_PREFIX}{fav.user_id}")

    return row["id"]


# =========================
# DELETE BY ROLE+USER
# =========================
async def delete_favorite(user_id: int, role_id: int):
    await database.execute(
        f"""
        DELETE FROM {TABLE_NAME}
        WHERE user_id = :user_id AND role_id = :role_id
        """,
        {"user_id": user_id, "role_id": role_id}
    )

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"{USER_CACHE_PREFIX}{user_id}")

    return True


# =========================
# DELETE BY ID
# =========================
async def delete_by_id(fav_id: int):
    fav = await get_by_id(fav_id)

    await database.execute(
        f"DELETE FROM {TABLE_NAME} WHERE id = :fav_id",
        {"fav_id": fav_id}
    )

    cache_repository.remove_cache_entity(f"favorite_{fav_id}")
    cache_repository.remove_cache_entity(ALL_CACHE_KEY)

    if fav:
        cache_repository.remove_cache_entity(f"{USER_CACHE_PREFIX}{fav.user_id}")

    return fav_id


# =========================
# ROLE DELETED (bulk cleanup)
# =========================
async def role_deleted(role_id: int) -> int:
    rows = await database.fetch_all(
        f"SELECT id, user_id FROM {TABLE_NAME} WHERE role_id = :role_id",
        {"role_id": role_id}
    )

    for row in rows:
        row = dict(row)
        cache_repository.remove_cache_entity(f"favorite_{row['id']}")
        cache_repository.remove_cache_entity(f"{USER_CACHE_PREFIX}{row['user_id']}")

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)

    await database.execute(
        f"DELETE FROM {TABLE_NAME} WHERE role_id = :role_id",
        {"role_id": role_id}
    )

    return role_id


# =========================
# EXISTS CHECK
# =========================
async def is_favorite(user_id: int, role_id: int) -> bool:
    row = await database.fetch_one(
        f"""
        SELECT 1
        FROM {TABLE_NAME}
        WHERE user_id = :user_id AND role_id = :role_id
        LIMIT 1
        """,
        {"user_id": user_id, "role_id": role_id}
    )

    return row is not None