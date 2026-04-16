import os
from typing import Optional, List

from dotenv import load_dotenv
from openai import OpenAI

from model.exceptions import CustomExceptions
from model.role_request import RoleRequest
from model.role_response import RoleResponse
from repository import role_repository
from passlib.context import CryptContext
from repository.database import database
from service import favorite_role_service, gpt_service

ex=CustomExceptions()
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
API_URL = "http://localhost:8000"
def generate_role_summary_base(summary_data):
    context = summary_data["context"]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a military career matching assistant.\n"
                    "Your task is to summarize military roles in a way that helps match them to candidate profiles.\n"
                    "You do NOT output JSON.\n"
                    "You only write a short structured explanation.\n"
                    "Focus on: role intensity, combat level, required skills, and suitability for candidates.\n"
                    "Be factual, concise, and avoid speculation."
                )
            },
            {
                "role": "user",
                "content": (
                    "Summarize the following role(s) in 2-3 sentences.\n"
                    "Focus on:\n"
                    "- What the role does\n"
                    "- Who it suits best\n"
                    "- Key demands (physical / technical / leadership)\n\n"
                    f"{context}"
                )
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content.strip()


## Checks if role exists by id
## Raises exception if not found
async def get_by_id(role_id: int) -> Optional[RoleResponse]:
    role = await role_repository.get_by_id(role_id)
    if not role:
        raise ex.role_not_found_exception()
    return role



## Checks if role name exists
## Raises exception if not found
async def get_role_by_name(role_name: str) -> RoleResponse:
    role= await role_repository.get_by_name(role_name)
    if not role:
        raise ex.role_not_found_exception()
    return role



## Checks if role name is unique
## Returns True if unique, False otherwise
async def validate_unique_role_name(role_name: str) -> bool:
    existing_role = await role_repository.get_by_name(role_name)
    return existing_role is None



## Returns all roles
async def get_all() -> List[RoleResponse]:
    roles_list= await role_repository.get_all()
    return roles_list



## Creates a new role
## Checks name uniqueness, saves role
async def create_role(new_role: RoleRequest) -> int:
    if await validate_unique_role_name(new_role.role_name):
        role_id = await role_repository.create_role(new_role)
        return role_id
    else:
        raise ex.role_name_taken_exception()


## Creates new roles
## Checks name uniqueness, saves role
async def create_roles(new_roles: List[RoleRequest]) -> List[int]:
    ids=[]
    for role in new_roles:
        if await validate_unique_role_name(role.role_name):
            role_id = await role_repository.create_role(role)
            ids.append(role_id)
        else:
            raise ex.role_name_taken_exception()
    return ids


## Updates an existing role
## Checks role existence, name uniqueness
async def update_role(role_id: int, updated_role: RoleRequest):
    existing_role = await role_repository.get_by_id(role_id)
    if not existing_role:
        raise ex.role_not_found_exception()
    if updated_role.role_name != existing_role.role_name:
        is_unique = await validate_unique_role_name(updated_role.role_name)
        if not is_unique:
            raise ex.role_name_taken_exception()
    return await role_repository.update_role(role_id, updated_role)


## Sets a summary for a role
async def set_summaries(role_ids: List[int]):
    for id in role_ids:
        existing_role = await role_repository.get_by_id(id)
        if not existing_role:
            raise ex.role_not_found_exception()
        summary = await generate_role_summary_by_id (id)
        await role_repository.set_summary(id, summary)
    return True


## Deletes a role and all related data
## Checks role existence
async def delete_role(role_id: int) -> Optional[str]:
    existing_role = await role_repository.get_by_id(role_id)
    if not existing_role:
        raise ex.role_not_found_exception()
    async with database.transaction():
        await favorite_role_service.role_deleted(role_id)
        ##  add here all the sub deleting
        await role_repository.delete_role(role_id)

    return f"The role {existing_role.role_name} and all associated data were deleted"


async def generate_role_summary_by_id(r_id: int) -> str:
    try:
        summary_data = await gpt_service.build_role_summary_text_base(r_id)
        return generate_role_summary_base(summary_data)

    except Exception as e:
        print(f"[ERROR] Failed to generate OpenAI summary for r_id={r_id} | {e}")
        raise ex.gpt_failed()



