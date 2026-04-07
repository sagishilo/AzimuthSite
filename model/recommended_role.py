import datetime
from typing import Optional
from pydantic import BaseModel

class RecommendedRole(BaseModel):
    id: Optional[int] = None
    role_id: int
    questionnaire_id: int
    created_date: datetime.date
    user_id: int