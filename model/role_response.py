from typing import Optional
from pydantic import BaseModel

class RoleResponse(BaseModel):
    id: Optional[int] = None
    role_name: str
    info: str
    min_profile: int = 0
    close_base: bool = True
    combat_role: bool = False
    location: str
    role_image_url: Optional[str] = None