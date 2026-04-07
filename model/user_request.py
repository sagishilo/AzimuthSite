from pydantic import BaseModel


class UserRequest(BaseModel):
    full_name: str
    address: str
    user_name: str
    password: str