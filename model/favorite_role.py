from typing import Optional
from pydantic import BaseModel


class FavoriteRole (BaseModel):
    id: Optional[int] = None
    user_id: int
    role_id: int
