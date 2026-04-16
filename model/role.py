from typing import Optional
from pydantic import BaseModel

class Role(BaseModel):
    id: Optional[int] = None
    role_name: str
    info: str = None
    min_profile: int = 0
    close_base: bool = True
    combat_role: bool = False
    location: str = None
    role_image_url: Optional[str] = None
    role_summary: str = None