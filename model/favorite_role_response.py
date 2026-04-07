from typing import Optional
from pydantic import BaseModel
from model.role_response import RoleResponse


class FavoriteRoleResponse (BaseModel):
    id: Optional[int]
    user_id: int
    role: RoleResponse
