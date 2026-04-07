from typing import Optional
from pydantic import BaseModel


class UserQuestionnaireResponse(BaseModel):
    id: Optional[int] = None
    summary_text: str