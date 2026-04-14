from datetime import datetime
from typing import List, Optional
from model.exceptions import CustomExceptions
from model.recommended_role import RecommendedRole
from model.recommended_role_response import RecommendedRoleResponse
from repository import recommended_role_repository
from service import user_service, questionnaire_service, role_service

ex = CustomExceptions()


async def validate_role(role_id: int):
    role= await role_service.get_by_id(role_id)
    if not role:
        raise ex.role_not_found_exception()

async def validate_questionnaire(questionnaire_id: int):
    questionnaire = await questionnaire_service.get_questionnaire_summary_by_id(questionnaire_id)
    if not questionnaire:
        raise ex.questionnaire_not_found_exception()

async def validate_user(user_id: int):
    user = await user_service.get_by_id(user_id)
    if not user:
        raise ex.user_not_found_exception()

# =========================
# GET
# =========================

async def get_recommended_role_by_id(rec_id: int) -> Optional[RecommendedRoleResponse]:
    rec = await recommended_role_repository.get_by_id(rec_id)
    if not rec:
        raise ex.recommended_not_found_exception()
    return rec


async def get_all_recommended_roles() -> List[RecommendedRoleResponse]:
    return await recommended_role_repository.get_all()


async def get_recommended_roles_by_user(user_id: int) -> List[RecommendedRoleResponse]:
    user= await user_service.get_by_id(user_id)
    if not user:
        raise ex.user_not_found_exception()
    rec=await recommended_role_repository.get_by_user_id(user_id)
    if len(rec)==0:
        raise ex.bad_request_exception("There are no recommended roles to this user.. YET!")
    return rec


async def get_recommended_roles_by_questionnaire(questionnaire_id: int) -> List[RecommendedRoleResponse]:
    questionnaire= await questionnaire_service.get_questionnaire_summary_by_id(questionnaire_id)
    if not questionnaire:
        raise ex.questionnaire_not_found_exception()
    rec=await recommended_role_repository.get_by_questionnaire_id(questionnaire_id)
    if len(rec)==0:
        raise ex.bad_request_exception("There is no recommended role to this yet")
    return rec




async def create_recommended_role(new_rec: RecommendedRole) -> int:
    await validate_role(new_rec.role_id)
    await validate_questionnaire(new_rec.questionnaire_id)
    await validate_user(new_rec.user_id)
    return await recommended_role_repository.create_recommended_role(new_rec)




async def update_recommended_role(rec_id: int, updated: RecommendedRole) -> Optional[int]:
    existing = await recommended_role_repository.get_by_id(rec_id)
    if not existing:
        raise ex.recommended_not_found_exception()

    return await recommended_role_repository.update_recommended_role(rec_id, updated)



async def delete_recommended_role(rec_id: int) -> int:

    existing = await recommended_role_repository.get_by_id(rec_id)
    if not existing:
        raise ex.recommended_not_found_exception()
    return await recommended_role_repository.delete_recommended_role(rec_id)



async def delete_recommended_roles_by_user(user_id: int):
    await recommended_role_repository.delete_by_user_id(user_id)



