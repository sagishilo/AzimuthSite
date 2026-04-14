import os
from typing import List, Optional
from dotenv import load_dotenv
from openai import OpenAI

from model.user_questionnaire import UserQuestionnaire
from model.user_questionnaire_request import UserQuestionnaireRequest
from model.user_questionnaire_response import UserQuestionnaireResponse

from repository import questionnaire_repository
from model.exceptions import CustomExceptions
from service import user_service, gpt_service

ex = CustomExceptions()


# =========================
# HELPERS
# =========================


async def validate_user(user_id: int):
    user = await user_service.get_by_id(user_id)
    if not user:
        raise ex.user_not_found_exception()

async def validate_request(req: UserQuestionnaireRequest):
    await validate_user(req.user_id)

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

def generate_questionnaire_summary_base(summary_data):
    context = summary_data["context"]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert military recruiter assistant. "
                    "You summarize candidates into a short, clear evaluation."
                )
            },
            {
                "role": "user",
                "content": (
                    "Summarize the following candidate into 1-2 sentences. "
                    "Focus on suitability, strengths, and potential roles.\n\n"
                    f"{context}"
                )
            }
        ],
        temperature=0.4
    )

    return response.choices[0].message.content.strip()


# =========================
# GET
# =========================

async def get_questionnaire_summary_by_id(questionnaire_id: int)-> UserQuestionnaireResponse:
    questionnaire = await questionnaire_repository.get_summary_by_id(questionnaire_id)
    if not questionnaire:
        raise ex.questionnaire_not_found_exception()
    return questionnaire


async def get_full_questionnaire_by_id(questionnaire_id: int) -> UserQuestionnaire:
    questionnaire = await questionnaire_repository.get_full_by_id(questionnaire_id)
    if not questionnaire:
        raise ex.questionnaire_not_found_exception()
    return questionnaire


async def get_all_questionnaires() -> List[UserQuestionnaireResponse]:
    return await questionnaire_repository.get_all()


async def get_all_questionnaires_by_user(user_id: int) -> List[UserQuestionnaireResponse]:
    await validate_user(user_id)
    return await questionnaire_repository.get_all_by_user_id(user_id)


async def create_questionnaire(req: UserQuestionnaireRequest) -> int:
    await validate_request(req)
    req_id=await questionnaire_repository.create_questionnaire(req)
    summary=await generate_questionnaire_summary_by_full(req)
    await questionnaire_repository.set_summary(req_id,summary)
    return req_id


# =========================
# UPDATE
# =========================

async def update_questionnaire(questionnaire_id: int,req: UserQuestionnaireRequest) -> int:

    await validate_request(req)
    existing = await questionnaire_repository.get_full_by_id(questionnaire_id)
    if not existing:
        raise ex.questionnaire_not_found_exception()

    await questionnaire_repository.update_questionnaire(questionnaire_id, req)
    summary = await generate_questionnaire_summary_by_full(req)
    await questionnaire_repository.set_summary(questionnaire_id, summary)
    return questionnaire_id


# =========================
# DELETE
# =========================

async def delete_questionnaire(questionnaire_id: int) -> int:

    existing = await questionnaire_repository.get_full_by_id(questionnaire_id)

    if not existing:
        raise ex.questionnaire_not_found_exception()

    return await questionnaire_repository.delete_questionnaire(questionnaire_id)



async def get_latest_questionnaire_by_user(user_id: int) -> Optional[UserQuestionnaireResponse]:
    questionnaires = await questionnaire_repository.get_all_by_user_id(user_id)

    if not questionnaires:
        return None

    return questionnaires[0]






load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
API_URL = "http://localhost:8000"
async def generate_questionnaire_summary_by_id(q_id: int) -> str:
    try:
        summary_data = await gpt_service.build_summary_text_by_id(q_id)
        return generate_questionnaire_summary_base(summary_data)

    except Exception as e:
        print(f"[ERROR] Failed to generate OpenAI summary for q_id={q_id} | {e}")
        raise ex.gpt_failed()



async def generate_questionnaire_summary_by_full(q: UserQuestionnaireRequest) -> str:
    try:
        summary_data = await gpt_service.build_summary_text_by_full(q)
        return generate_questionnaire_summary_base(summary_data)

    except Exception as e:
        print(f"[ERROR] Failed to generate OpenAI summary for user {q.user_id} | {e}")
        raise ex.gpt_failed()