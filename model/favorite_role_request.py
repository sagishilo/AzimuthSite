from pydantic import BaseModel


class FavoriteItemRequest (BaseModel):
    user_id: int
    role_id: int
