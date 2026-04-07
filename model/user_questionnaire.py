from typing import Optional
from pydantic import BaseModel, Field


class UserQuestionnaire(BaseModel):
    id: Optional[int] = None
    user_id: int

    is_closed_base: bool = False
    is_combat_service: bool = False
    is_longer_service: bool = False
    is_leadership_ready: bool = False
    is_close_to_home: bool = False
    is_gender_unit: bool = False

    languages: Optional[str] = ""
    interests: Optional[str] = None
    professional_background: Optional[str] = None

    motivation_score: int = Field(default=0, ge=0, le=5)
    rank_friends_for_life: int = Field(default=0, ge=0, le=5)
    rank_money: int = Field(default=0, ge=0, le=5)
    rank_profession_for_life: int = Field(default=0, ge=0, le=5)
    rank_tech_knowledge: int = Field(default=0, ge=0, le=5)
    rank_physical_fitness: int = Field(default=0, ge=0, le=5)

    summary_text: str =""

