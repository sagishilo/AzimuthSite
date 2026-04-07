import datetime
from typing import Optional
from pydantic import BaseModel
from model.role_response import RoleResponse
from model.user_questionnaire_response import UserQuestionnaireResponse


class RecommendedRoleResponse(BaseModel):
    id: Optional[int] = None
    role: RoleResponse
    user_id: int
    created_date: datetime.date
    questionnaire: UserQuestionnaireResponse