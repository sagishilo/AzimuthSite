from pydantic import BaseModel


class FavoriteRoleRequest (BaseModel):
    user_id: int
    role_id: int
