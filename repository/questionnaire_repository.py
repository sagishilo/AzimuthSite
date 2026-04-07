from typing import Optional, List
import json
from databases.interfaces import Record
from model.login_request import LoginRequest
from model.user_questionnaire import UserQuestionnaire
from model.user_questionnaire_response import UserQuestionnaireResponse
from model.user_questionnaire_request import UserQuestionnaireRequest
from repository import cache_repository
from repository.database import database
from passlib.hash import bcrypt
all_cache_key = "all_questionnaires_summary"
TABLE_NAME = "user_questionnaires"



def build_a_questionnaire_by_row(row: Record):
    return UserQuestionnaire(
        id= row["id"],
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



##Returns a specific full questionnaire by its id
async def get_questionnaire_summary_by_id(questionnaire_id: int) -> Optional[UserQuestionnaireResponse]:
    query = f"""
            SELECT id, summary_text FROM {TABLE_NAME}
            WHERE id = :questionnaire_id;
        """
    row = await database.fetch_one(query, values={"questionnaire_id": questionnaire_id})
    if row is None:
        return None
    return UserQuestionnaireResponse(
        id=row["id"],
        summary_text=row["summary_text"]
    )



##Returns a specific full questionnaire by its id
async def get_full_questionnaire_by_id(questionnaire_id: int) -> Optional[UserQuestionnaire]:
    cache_key=f"questionnaire_{questionnaire_id}"
    if cache_repository.is_key_exists(cache_key):
        questionnaire_dict = json.loads(cache_repository.get_cache_entity(cache_key))
        return UserQuestionnaire(**questionnaire_dict)

    query = f"""
        SELECT * FROM {TABLE_NAME}
        WHERE id = :questionnaire_id;
    """
    row = await database.fetch_one(query, values={"questionnaire_id": questionnaire_id})
    if row is None:
        return None
    questionnaire= build_a_questionnaire_by_row(row)
    questionnaire_json = json.dumps(questionnaire.model_dump())
    cache_repository.create_cache_entity(cache_key, questionnaire_json)
    return questionnaire




##Returns all questionnaires summary
async def get_all() -> List[UserQuestionnaireResponse]:
    if cache_repository.is_key_exists(all_cache_key):
        questionnaires_dict = json.loads(cache_repository.get_cache_entity(all_cache_key))
        return [UserQuestionnaireResponse(**questionnaire) for questionnaire in questionnaires_dict]

    query = f"SELECT id, summary_text FROM {TABLE_NAME}"
    result = await database.fetch_all(query)
    questionnaires =[]
    for row in result:
        questionnaires.append(UserQuestionnaireResponse(
            id=row["id"],
            summary_text=row["summary_text"]))
    questionnaires_json = json.dumps([questionnaire.model_dump() for questionnaire in questionnaires])
    cache_repository.create_cache_entity(all_cache_key, questionnaires_json)
    return questionnaires




##Creates a new questionnaire
async def create_questionnaire(new_questionnaire: UserQuestionnaireRequest) -> int:
    query = f"""
        INSERT INTO {TABLE_NAME} 
        (id,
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
        rank_physical_fitness,
        summary_text)
        
        VALUES (
        :id,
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
        :rank_physical_fitness,
        :summary_text)
    """
    questionnaire_dict = new_questionnaire.model_dump()
    questionnaire_dict.pop("id", None)
    values = {**questionnaire_dict}

    await database.execute(query, values)
    row = await database.fetch_one("SELECT LAST_INSERT_ID() AS id")
    cache_repository.remove_cache_entity(all_cache_key)
    return row["id"]





##Updates a specific questionnaire
async def update_questionnaire(questionnaire_id: int, updated_questionnaire: UserQuestionnaireRequest) -> int:
    cache_key=f"user_{questionnaire_id}"

    query = f"""
        UPDATE {TABLE_NAME}
        SET
        user_id=:user_id,
        is_closed_base=:is_closed_base,
        is_combat_service=:is_combat_service,
        is_longer_service=:is_longer_service,
        is_leadership_ready=:is_leadership_ready,
        is_close_to_home=:is_close_to_home,
        is_gender_unit=:is_gender_unit,
        languages=:languages,
        interests=:interests,
        professional_background=:professional_background,
        motivation_score=:motivation_score,
        rank_friends_for_life=:rank_friends_for_life,
        rank_money=:rank_money,
        rank_profession_for_life=:rank_profession_for_life,
        rank_tech_knowledge=:rank_tech_knowledge,
        rank_physical_fitness=:rank_physical_fitness,
        summary_text=:summary_text
        
        WHERE id = :questionnaire_id
    """
    questionnaire_dict = updated_questionnaire.model_dump()
    questionnaire_dict.pop("id", None)
    values = {**questionnaire_dict, "questionnaire_id": questionnaire_id}

    async with database.transaction():
        cache_repository.remove_cache_entity(all_cache_key)
        cache_repository.remove_cache_entity(cache_key)

    return await database.execute(query, values)




##Deletes a specific questionnaire by its id
async def delete_questionnaire(questionnaire_id: int):
    cache_key=f"questionnaire_{questionnaire_id}"

    query = f"DELETE FROM {TABLE_NAME} WHERE id = :questionnaire_id"
    await database.execute(query, {"questionnaire_id": questionnaire_id})

    cache_repository.remove_cache_entity(all_cache_key)
    cache_repository.remove_cache_entity(cache_key)
    return questionnaire_id



##Returns all users questionnaire by its id
async def get_all_by_user_id(user_id: str) -> List[UserQuestionnaireResponse]:
    query = f"SELECT id, summary_text FROM {TABLE_NAME} WHERE user_id=:user_id"
    result = await database.fetch_all(query)
    questionnaires = []
    for row in result:
        questionnaires.append(UserQuestionnaireResponse(
            id=row["id"],
            summary_text=row["summary_text"]))
    return questionnaires



