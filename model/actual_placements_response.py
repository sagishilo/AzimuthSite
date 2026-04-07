from typing import Optional
from pydantic import BaseModel, Field

from model.role_response import RoleResponse
from model.sex_option import SexOption


class ActualPlacementsResponse (BaseModel):
    id: Optional[int] = None
    sex: SexOption
    profile: Optional[int] = 0
    defect_section: Optional[str] = ""
    instructional_score: int = Field(default=0, ge=0, le=5)
    command_score: int = Field(default=0, ge=0, le=5)
    attention_score: int = Field(default=0, ge=0, le=5)
    technical_operation_score: int = Field(default=0, ge=0, le=5)
    human_care_score: int = Field(default=0, ge=0, le=5)
    investment_and_perseverance_score: int = Field(default=0, ge=0, le=5)
    spatial_perception_score: int = Field(default=0, ge=0, le=5)
    information_processing_score: int = Field(default=0, ge=0, le=5)
    framework_behavior_score: int = Field(default=0, ge=0, le=5)
    management_and_organization_score: int = Field(default=0, ge=0, le=5)
    teamwork_score: int = Field(default=0, ge=0, le=5)
    maturity_score: int = Field(default=0, ge=0, le=5)

    placed_role: RoleResponse
    placement_year: int
