from typing import Optional, List
import json
from databases.interfaces import Record
from model.recommended_role import RecommendedRole
from repository import cache_repository
from repository.database import database

TABLE_NAME = "recommended_role"
ALL_CACHE_KEY = "all_recommended_roles"


def map_row_to_recommended_role(row: Record) -> RecommendedRole:
    return RecommendedRole(
        id=row["id"],
        role_id=row["role_id"],
        questionnaire_id=row["questionnaire_id"],
        user_id=row["user_id"],
        created_date=row["created_date"],
    )


async def get_by_id(rec_id: int) -> Optional[RecommendedRole]:
    cache_key = f"recommended_role_{rec_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return RecommendedRole(**data)

    query = f"""
        SELECT id, role_id, questionnaire_id, user_id, created_date
        FROM {TABLE_NAME}
        WHERE id = :rec_id
    """

    row = await database.fetch_one(query, {"rec_id": rec_id})

    if not row:
        return None
    rec = map_row_to_recommended_role(row)

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps(rec.model_dump(), default=str)
    )
    return rec


async def get_all() -> List[RecommendedRole]:
    if cache_repository.is_key_exists(ALL_CACHE_KEY):
        data = json.loads(cache_repository.get_cache_entity(ALL_CACHE_KEY))
        return [RecommendedRole(**item) for item in data]

    query = f"""
        SELECT id, role_id, questionnaire_id, user_id, created_date
        FROM {TABLE_NAME}
    """

    rows = await database.fetch_all(query)

    results = [map_row_to_recommended_role(row) for row in rows]
    cache_repository.create_cache_entity(
        ALL_CACHE_KEY,
        json.dumps([r.model_dump() for r in results], default=str)
    )
    return results


async def create_recommended_role(role_id: int, questionnaire_id: int,user_id: int) -> int:

    query = f"""
        INSERT INTO {TABLE_NAME}
        (role_id, questionnaire_id, user_id)
        VALUES (:role_id, :questionnaire_id, :user_id)
    """

    values = {
        "role_id": role_id,
        "questionnaire_id": questionnaire_id,
        "user_id": user_id
    }

    await database.execute(query, values)

    row = await database.fetch_one("SELECT LAST_INSERT_ID() AS id")

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"recommended_roles_user_{user_id}")
    return row["id"]


async def get_by_user_id(user_id: int) -> List[RecommendedRole]:
    cache_key = f"recommended_roles_user_{user_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return [RecommendedRole(**item) for item in data]

    query = f"""
        SELECT id, role_id, questionnaire_id, user_id, created_date
        FROM {TABLE_NAME}
        WHERE user_id = :user_id
        ORDER BY created_at DESC
    """

    rows = await database.fetch_all(query, {"user_id": user_id})

    results = [map_row_to_recommended_role(row) for row in rows]

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps([r.model_dump() for r in results], default=str)
    )

    return results


async def get_by_questionnaire_id(questionnaire_id: int) -> List[RecommendedRole]:
    query = f"""
        SELECT id, role_id, questionnaire_id, user_id, created_date
        FROM {TABLE_NAME}
        WHERE questionnaire_id = :questionnaire_id
        ORDER BY created_date DESC
    """

    rows = await database.fetch_all(query, {"questionnaire_id": questionnaire_id})

    return [map_row_to_recommended_role(row) for row in rows]


async def update_recommended_role(rec_id: int, updated: RecommendedRole) -> Optional[int]:

    cache_key = f"recommended_role_{rec_id}"
    values = updated.model_dump(exclude={"id"})
    query = f"""
        UPDATE {TABLE_NAME}
        SET
            role_id = :role_id,
            questionnaire_id = :questionnaire_id,
            user_id = :user_id
        WHERE id = :rec_id
    """
    values["rec_id"] = rec_id

    async with database.transaction():
        affected = await database.execute(query, values)

        cache_repository.remove_cache_entity(cache_key)
        cache_repository.remove_cache_entity(ALL_CACHE_KEY)
        cache_repository.remove_cache_entity(f"recommended_roles_user_{updated.user_id}")

    return affected


async def delete_recommended_role(rec_id: int) -> int:
    cache_key = f"recommended_role_{rec_id}"

    rec = await get_by_id(rec_id)
    query = f"DELETE FROM {TABLE_NAME} WHERE id = :rec_id"
    await database.execute(query, {"rec_id": rec_id})
    cache_repository.remove_cache_entity(cache_key)
    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    if rec:
        cache_repository.remove_cache_entity(f"recommended_roles_user_{rec.user_id}")
    return rec_id



async def delete_by_user_id(user_id: int):
    query = f"""
        DELETE FROM {TABLE_NAME}
        WHERE user_id = :user_id
    """

    await database.execute(query, {"user_id": user_id})

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"recommended_roles_user_{user_id}")