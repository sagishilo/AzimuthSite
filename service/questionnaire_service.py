from typing import List, Optional

from model.user_questionnaire import UserQuestionnaire
from model.user_questionnaire_request import UserQuestionnaireRequest
from model.user_questionnaire_response import UserQuestionnaireResponse

from repository import questionnaire_repository
from model.exceptions import CustomExceptions

ex = CustomExceptions()


# =========================
# HELPERS
# =========================

def _validate_positive_id(value: int, field_name: str):
    if not isinstance(value, int) or value <= 0:
        raise ex.bad_request_exception(f"{field_name} must be a positive integer")


def _validate_request(req: UserQuestionnaireRequest):
    if req.user_id <= 0:
        raise ex.bad_request_exception("user_id must be positive")

    score_fields = [
        req.motivation_score,
        req.rank_friends_for_life,
        req.rank_money,
        req.rank_profession_for_life,
        req.rank_tech_knowledge,
        req.rank_physical_fitness
    ]

    for score in score_fields:
        if score < 0 or score > 5:
            raise ex.bad_request_exception("Scores must be between 0 and 5")


# =========================
# GET
# =========================

async def get_questionnaire_summary_by_id(questionnaire_id: int)-> UserQuestionnaireResponse:

    _validate_positive_id(questionnaire_id, "questionnaire_id")
    questionnaire = await questionnaire_repository.get_summary_by_id(questionnaire_id)

    if not questionnaire:
        raise ex.questionnaire_not_found_exception()

    return questionnaire


async def get_full_questionnaire_by_id(questionnaire_id: int) -> UserQuestionnaire:

    _validate_positive_id(questionnaire_id, "questionnaire_id")
    questionnaire = await questionnaire_repository.get_full_by_id(questionnaire_id)
    if not questionnaire:
        raise ex.questionnaire_not_found_exception()
    return questionnaire


async def get_all_questionnaires() -> List[UserQuestionnaireResponse]:
    return await questionnaire_repository.get_all()


async def get_all_questionnaires_by_user(user_id: int) -> List[UserQuestionnaireResponse]:
    _validate_positive_id(user_id, "user_id")
    return await questionnaire_repository.get_all_by_user_id(user_id)



async def create_questionnaire(req: UserQuestionnaireRequest) -> int:
    _validate_request(req)

    return await questionnaire_repository.create_questionnaire(req)


# =========================
# UPDATE
# =========================

async def update_questionnaire(questionnaire_id: int,req: UserQuestionnaireRequest) -> int:

    _validate_positive_id(questionnaire_id, "questionnaire_id")
    _validate_request(req)
    existing = await questionnaire_repository.get_full_by_id(questionnaire_id)
    if not existing:
        raise ex.questionnaire_not_found_exception()

    return await questionnaire_repository.update_questionnaire(
        questionnaire_id,
        req
    )


# =========================
# DELETE
# =========================

async def delete_questionnaire(questionnaire_id: int) -> int:
    _validate_positive_id(questionnaire_id, "questionnaire_id")

    existing = await questionnaire_repository.get_full_by_id(questionnaire_id)

    if not existing:
        raise ex.questionnaire_not_found_exception()

    return await questionnaire_repository.delete_questionnaire(questionnaire_id)



async def get_latest_questionnaire_by_user(user_id: int) -> Optional[UserQuestionnaireResponse]:


    _validate_positive_id(user_id, "user_id")

    questionnaires = await questionnaire_repository.get_all_by_user_id(user_id)

    if not questionnaires:
        return None

    return questionnaires[0]  # בגלל ORDER BY DESC


async def create_and_return_full(req: UserQuestionnaireRequest) -> UserQuestionnaire:


    _validate_request(req)
    new_id = await questionnaire_repository.create_questionnaire(req)
    questionnaire = await questionnaire_repository.get_full_by_id(new_id)

    if not questionnaire:
        raise ex.questionnaire_not_found_exception()

    return questionnaire