from typing import Optional, List
import json
from databases.interfaces import Record

from model.user_questionnaire import UserQuestionnaire
from model.user_questionnaire_response import UserQuestionnaireResponse
from model.user_questionnaire_request import UserQuestionnaireRequest

from repository import cache_repository
from repository.database import database

TABLE_NAME = "user_questionnaires"
ALL_CACHE_KEY = "all_questionnaires_summary"


# =========================
# MAPPERS
# =========================

def map_row_to_questionnaire(row: Record) -> UserQuestionnaire:
    return UserQuestionnaire(
        id=row["id"],
        user_id=row["user_id"],
        is_closed_base=row["is_closed_base"],
        is_combat_service=row["is_combat_service"],
        is_longer_service=row["is_longer_service"],
        is_leadership_ready=row["is_leadership_ready"],
        is_close_to_home=row["is_close_to_home"],
        is_gender_unit=row["is_gender_unit"],
        languages=row["languages"],
        interests=row["interests"],
        professional_background=row["professional_background"],
        motivation_score=row["motivation_score"],
        rank_friends_for_life=row["rank_friends_for_life"],
        rank_money=row["rank_money"],
        rank_profession_for_life=row["rank_profession_for_life"],
        rank_tech_knowledge=row["rank_tech_knowledge"],
        rank_physical_fitness=row["rank_physical_fitness"],
        summary_text=row["summary_text"]
    )


def map_row_to_summary(row: Record) -> UserQuestionnaireResponse:
    return UserQuestionnaireResponse(
        id=row["id"],
        summary_text=row["summary_text"]
    )


# =========================
# READ
# =========================

async def get_summary_by_id(questionnaire_id: int) -> Optional[UserQuestionnaireResponse]:
    query = f"""
        SELECT id, summary_text 
        FROM {TABLE_NAME}
        WHERE id = :questionnaire_id
    """

    row = await database.fetch_one(query, {"questionnaire_id": questionnaire_id})

    if not row:
        return None

    return map_row_to_summary(row)


async def get_full_by_id(questionnaire_id: int) -> Optional[UserQuestionnaire]:
    cache_key = f"questionnaire_{questionnaire_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return UserQuestionnaire(**data)

    query = f"""
        SELECT * FROM {TABLE_NAME}
        WHERE id = :questionnaire_id
    """

    row = await database.fetch_one(query, {"questionnaire_id": questionnaire_id})

    if not row:
        return None

    questionnaire = map_row_to_questionnaire(row)

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps(questionnaire.model_dump(), default=str)
    )

    return questionnaire


async def get_all() -> List[UserQuestionnaireResponse]:
    if cache_repository.is_key_exists(ALL_CACHE_KEY):
        data = json.loads(cache_repository.get_cache_entity(ALL_CACHE_KEY))
        return [UserQuestionnaireResponse(**item) for item in data]

    query = f"""
        SELECT id, summary_text 
        FROM {TABLE_NAME}
    """

    rows = await database.fetch_all(query)

    results = [map_row_to_summary(row) for row in rows]

    cache_repository.create_cache_entity(
        ALL_CACHE_KEY,
        json.dumps([r.model_dump() for r in results], default=str)
    )

    return results


async def get_all_by_user_id(user_id: int) -> List[UserQuestionnaireResponse]:
    cache_key = f"user_questionnaires_{user_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return [UserQuestionnaireResponse(**item) for item in data]

    query = f"""
        SELECT id, summary_text 
        FROM {TABLE_NAME}
        WHERE user_id = :user_id
        ORDER BY id DESC
    """

    rows = await database.fetch_all(query, {"user_id": user_id})

    results = [map_row_to_summary(row) for row in rows]

    cache_repository.create_cache_entity(
        cache_key,
        json.dumps([r.model_dump() for r in results], default=str)
    )

    return results


# =========================
# CREATE
# =========================

async def create_questionnaire(new_questionnaire: UserQuestionnaireRequest) -> int:
    query = f"""
        INSERT INTO {TABLE_NAME} 
        (
            user_id,
            is_closed_base,
            is_combat_service,
            is_longer_service,
            is_leadership_ready,
            is_close_to_home,
            is_gender_unit,
            languages,
            interests,
            professional_background,
            motivation_score,
            rank_friends_for_life,
            rank_money,
            rank_profession_for_life,
            rank_tech_knowledge,
            rank_physical_fitness
        )
        VALUES (
            :user_id,
            :is_closed_base,
            :is_combat_service,
            :is_longer_service,
            :is_leadership_ready,
            :is_close_to_home,
            :is_gender_unit,
            :languages,
            :interests,
            :professional_background,
            :motivation_score,
            :rank_friends_for_life,
            :rank_money,
            :rank_profession_for_life,
            :rank_tech_knowledge,
            :rank_physical_fitness
            )
    """

    values = new_questionnaire.model_dump()

    await database.execute(query, values)
    row = await database.fetch_one("SELECT LAST_INSERT_ID() AS id")

    # cache invalidation
    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"user_questionnaires_{values['user_id']}")

    return row["id"]


# =========================
# UPDATE
# =========================

async def update_questionnaire(questionnaire_id: int,updated_questionnaire: UserQuestionnaireRequest) -> int:

    cache_key = f"questionnaire_{questionnaire_id}"

    query = f"""
        UPDATE {TABLE_NAME}
        SET
            user_id = :user_id,
            is_closed_base = :is_closed_base,
            is_combat_service = :is_combat_service,
            is_longer_service = :is_longer_service,
            is_leadership_ready = :is_leadership_ready,
            is_close_to_home = :is_close_to_home,
            is_gender_unit = :is_gender_unit,
            languages = :languages,
            interests = :interests,
            professional_background = :professional_background,
            motivation_score = :motivation_score,
            rank_friends_for_life = :rank_friends_for_life,
            rank_money = :rank_money,
            rank_profession_for_life = :rank_profession_for_life,
            rank_tech_knowledge = :rank_tech_knowledge,
            rank_physical_fitness = :rank_physical_fitness
        WHERE id = :questionnaire_id
    """

    values = {
        **updated_questionnaire.model_dump(),
        "questionnaire_id": questionnaire_id
    }

    async with database.transaction():
        affected = await database.execute(query, values)

        cache_repository.remove_cache_entity(cache_key)
        cache_repository.remove_cache_entity(ALL_CACHE_KEY)
        cache_repository.remove_cache_entity(
            f"user_questionnaires_{values['user_id']}"
        )

    return affected


async def set_summary(questionnaire_id: int,summary: str) -> int:

    cache_key = f"questionnaire_{questionnaire_id}"
    query = f"""
        UPDATE {TABLE_NAME}
        SET
            summary_text = :summary_text
        WHERE id = :questionnaire_id
    """

    values = {
        "summary_text": summary,
        "questionnaire_id": questionnaire_id
    }
    async with database.transaction():
        affected = await database.execute(query, values)
        cache_repository.remove_cache_entity(cache_key)
        cache_repository.remove_cache_entity(ALL_CACHE_KEY)
        cache_repository.remove_cache_entity(
            f"user_questionnaires_{values['questionnaire_id']}"
        )

    return affected


# =========================
# DELETE
# =========================

async def delete_questionnaire(questionnaire_id: int) -> int:
    cache_key = f"questionnaire_{questionnaire_id}"
    existing = await get_full_by_id(questionnaire_id)
    query = f"DELETE FROM {TABLE_NAME} WHERE id = :questionnaire_id"
    await database.execute(query, {"questionnaire_id": questionnaire_id})

    cache_repository.remove_cache_entity(cache_key)
    cache_repository.remove_cache_entity(ALL_CACHE_KEY)

    if existing:
        cache_repository.remove_cache_entity(
            f"user_questionnaires_{existing.user_id}"
        )

    return questionnaire_id