from datetime import datetime
from typing import List, Optional
from model.exceptions import CustomExceptions
from model.recommended_role import RecommendedRole
from model.recommended_role_response import RecommendedRoleResponse
from repository import recommended_role_repository
from service import user_service, questionnaire_service

ex = CustomExceptions()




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
    return await recommended_role_repository.get_by_user_id(user_id)


async def get_recommended_roles_by_questionnaire(questionnaire_id: int) -> List[RecommendedRoleResponse]:
    questionnaire= await questionnaire_service.get_by_id(questionnaire_id)
    if not questionnaire:
        raise ex.questionnaire_not_found_exception()
    return await recommended_role_repository.get_by_questionnaire_id(questionnaire_id)




async def create_recommended_role(role_id: int, questionnaire_id: int, user_id: int) -> int:

    return await recommended_role_repository.create_recommended_role(
        role_id,
        questionnaire_id,
        user_id
    )




async def update_recommended_role(rec_id: int,role_id: int,questionnaire_id: int,
                                  user_id: int, created_date: datetime) -> Optional[int]:


    existing = await recommended_role_repository.get_by_id(rec_id)
    if not existing:
        raise ex.recommended_not_found_exception()

    updated = RecommendedRole(
        id=rec_id,
        role_id=role_id,
        questionnaire_id=questionnaire_id,
        user_id=user_id,
        created_date= created_date
    )
    return await recommended_role_repository.update_recommended_role(rec_id, updated)



async def delete_recommended_role(rec_id: int) -> int:

    existing = await recommended_role_repository.get_by_id(rec_id)
    if not existing:
        raise ex.recommended_not_found_exception()
    return await recommended_role_repository.delete_recommended_role(rec_id)



async def delete_recommended_roles_by_user(user_id: int):
    await recommended_role_repository.delete_by_user_id(user_id)



