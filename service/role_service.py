from typing import Optional, List
from model.exceptions import CustomExceptions
from model.role_request import RoleRequest
from model.role_response import RoleResponse
from repository import role_repository
from passlib.context import CryptContext
from repository.database import database
from service import favorite_role_service

ex=CustomExceptions()
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")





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



