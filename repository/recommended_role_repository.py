from typing import Optional, List
import json
from datetime import datetime
from databases.interfaces import Record
from model.recommended_role import RecommendedRole
from model.recommended_role_response import RecommendedRoleResponse
from model.role_response import RoleResponse
from model.user_questionnaire_response import UserQuestionnaireResponse
from repository import cache_repository
from repository.database import database

TABLE_NAME = "recommended_role"
ALL_CACHE_KEY = "all_recommended_roles"


# ======================
# Utils
# ======================

def normalize_created_date(row: Record):
    if not row:
        return None
    row_dict = dict(row)

    if isinstance(row_dict.get("created_date"), datetime):
        row_dict["created_date"] = row_dict["created_date"].date()

    return row_dict


# ======================
# Mappers
# ======================

def map_row_to_recommended_role_response(row: Record) -> RecommendedRoleResponse:
    role = RoleResponse(
        id=row["role_id"],
        role_name=row["role_name"],
        info=row["info"],
        min_profile=row["min_profile"],
        close_base=row["close_base"],
        combat_role=row["combat_role"],
        location=row["location"],
        role_image_url=row["role_image_url"],
    )

    questionnaire = UserQuestionnaireResponse(
        id=row["questionnaire_id"],
        summary_text=row["summary_text"]
    )

    return RecommendedRoleResponse(
        id=row["id"],
        role=role,
        questionnaire=questionnaire,
        user_id=row["user_id"],
        created_date=row["created_date"],
    )


def map_row_to_recommended_role(row: Record) -> RecommendedRole:
    return RecommendedRole(
        id=row["id"],
        role_id=row["role_id"],
        questionnaire_id=row["questionnaire_id"],
        user_id=row["user_id"],
        created_date=row["created_date"],
    )


# ======================
# Query Builder
# ======================

def get_full_query(where_clause: str = "") -> str:
    return f"""
        SELECT 
            rr.id,
            rr.user_id,
            rr.created_date,

            r.id as role_id,
            r.role_name,
            r.info,
            r.min_profile,
            r.close_base,
            r.combat_role,
            r.location,
            r.role_image_url,

            q.id as questionnaire_id,
            q.summary_text

        FROM {TABLE_NAME} rr
        JOIN role r ON rr.role_id = r.id
        JOIN user_questionnaires q ON rr.questionnaire_id = q.id
        {where_clause}
    """


# ======================
# CRUD
# ======================

async def get_by_id(rec_id: int) -> Optional[RecommendedRoleResponse]:
    cache_key = f"recommended_role_{rec_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return RecommendedRoleResponse.model_validate(data)

    query = get_full_query("WHERE rr.id = :rec_id")
    row = await database.fetch_one(query, {"rec_id": rec_id})

    if not row:
        return None

    row = normalize_created_date(row)
    rec = map_row_to_recommended_role_response(row)

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps(rec.model_dump(mode="json"))
    )

    return rec


async def get_all() -> List[RecommendedRoleResponse]:
    if cache_repository.is_key_exists(ALL_CACHE_KEY):
        data = json.loads(cache_repository.get_cache_entity(ALL_CACHE_KEY))
        return [RecommendedRoleResponse.model_validate(item) for item in data]

    query = get_full_query()
    rows = await database.fetch_all(query)

    results = [
        map_row_to_recommended_role_response(normalize_created_date(row))
        for row in rows
    ]

    cache_repository.create_cache_entity(
        ALL_CACHE_KEY,
        json.dumps([r.model_dump(mode="json") for r in results])
    )

    return results


async def get_by_user_id(user_id: int) -> List[RecommendedRoleResponse]:
    cache_key = f"recommended_roles_user_{user_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return [RecommendedRoleResponse.model_validate(item) for item in data]

    query = get_full_query("""
        WHERE rr.user_id = :user_id
        ORDER BY rr.created_date DESC
    """)

    rows = await database.fetch_all(query, {"user_id": user_id})

    results = [
        map_row_to_recommended_role_response(normalize_created_date(row))
        for row in rows
    ]

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps([r.model_dump(mode="json") for r in results])
    )

    return results


async def get_by_questionnaire_id(questionnaire_id: int) -> List[RecommendedRoleResponse]:
    query = get_full_query("""
        WHERE rr.questionnaire_id = :questionnaire_id
        ORDER BY rr.created_date DESC
    """)

    rows = await database.fetch_all(query, {"questionnaire_id": questionnaire_id})

    return [
        map_row_to_recommended_role_response(normalize_created_date(row))
        for row in rows
    ]


async def create_recommended_role(new_rec: RecommendedRole) -> int:
    query = f"""
        INSERT INTO {TABLE_NAME}
        (role_id, questionnaire_id, user_id)
        VALUES (:role_id, :questionnaire_id, :user_id)
    """

    values = {
        "role_id": new_rec.role_id,
        "questionnaire_id": new_rec.questionnaire_id,
        "user_id": new_rec.user_id
    }

    rec_id = await database.execute(query, values)

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"recommended_roles_user_{new_rec.user_id}")

    return rec_id


async def update_recommended_role(rec_id: int, updated: RecommendedRole) -> Optional[int]:
    cache_key = f"recommended_role_{rec_id}"

    values = updated.model_dump(exclude={"id", "created_date"})
    values["rec_id"] = rec_id

    query = f"""
        UPDATE {TABLE_NAME}
        SET
            role_id = :role_id,
            questionnaire_id = :questionnaire_id,
            user_id = :user_id
        WHERE id = :rec_id
    """

    affected = await database.execute(query, values)

    cache_repository.remove_cache_entity(cache_key)
    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"recommended_roles_user_{updated.user_id}")

    return affected


async def delete_recommended_role(rec_id: int) -> int:
    cache_key = f"recommended_role_{rec_id}"

    rec = await get_by_id(rec_id)

    await database.execute(
        f"DELETE FROM {TABLE_NAME} WHERE id = :rec_id",
        {"rec_id": rec_id}
    )

    cache_repository.remove_cache_entity(cache_key)
    cache_repository.remove_cache_entity(ALL_CACHE_KEY)

    if rec:
        cache_repository.remove_cache_entity(f"recommended_roles_user_{rec.user_id}")

    return rec_id


async def delete_by_user_id(user_id: int):
    await database.execute(
        f"DELETE FROM {TABLE_NAME} WHERE user_id = :user_id",
        {"user_id": user_id}
    )

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"recommended_roles_user_{user_id}")