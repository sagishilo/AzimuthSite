from typing import Optional, List
import json
from databases.interfaces import Record
from model.role_request import RoleRequest
from model.role_response import RoleResponse
from repository import cache_repository
from repository.database import database
all_cache_key = "all_roles"
TABLE_NAME = "role"


def build_a_role_by_row(row: Record):
    return RoleResponse(
        id= row["id"],
        role_name=row["role_name"],
        info=row["info"],
        min_profile=row["min_profile"],
        close_base=row["close_base"],
        combat_role=row["combat_role"],
        location=row["location"],
        role_image_url=row["role_image_url"],

    )



##Returns a specific role by its id
async def get_by_id(role_id: int) -> Optional[RoleResponse]:
    cache_key=f"role_{role_id}"
    if cache_repository.is_key_exists(cache_key):
        user_dict = json.loads(cache_repository.get_cache_entity(cache_key))
        return RoleResponse(**user_dict)

    query = f"""
        SELECT * FROM {TABLE_NAME}
        WHERE id = :role_id;
    """
    row = await database.fetch_one(query, values={"role_id": role_id})
    if row is None:
        return None
    role= build_a_role_by_row(row)
    role_json = json.dumps(role.model_dump())
    cache_repository.create_cache_entity(cache_key, role_json)
    return role




##Returns all roles
async def get_all() -> List[RoleResponse]:
    if cache_repository.is_key_exists(all_cache_key):
        roles_dict = json.loads(cache_repository.get_cache_entity(all_cache_key))
        return [RoleResponse(**role) for role in roles_dict]

    query = f"""
        SELECT 
            *
        FROM {TABLE_NAME}
    """
    result = await database.fetch_all(query)
    roles= [build_a_role_by_row(row) for row in result]
    users_json = json.dumps([user.model_dump() for user in roles])
    cache_repository.create_cache_entity(all_cache_key, users_json)
    return roles




##Creates a new role
async def create_role(new_role: RoleRequest) -> int:
    query = f"""
        INSERT INTO {TABLE_NAME} 
        (role_name, info, min_profile, close_base, combat_role, location, role_image_url)
         VALUES (:role_name, :info, :min_profile, :close_base, :combat_role, :location, :role_image_url)
    """
    role_dict = new_role.model_dump()
    role_dict.pop("id", None)
    values = {**role_dict}

    await database.execute(query, values)
    row = await database.fetch_one("SELECT LAST_INSERT_ID() AS id")
    cache_repository.remove_cache_entity(all_cache_key)
    return row["id"]




##Updates a specific role
async def update_role(role_id: int, updated_role: RoleRequest) -> int:
    cache_key=f"role_{role_id}"

    query = f"""
        UPDATE {TABLE_NAME}
        SET
        role_name=:role_name,
        info=:info,
        min_profile=:min_profile,
        close_base=:close_base,
        combat_role=:combat_role,
        location=:location,
        role_image_url=:role_image_url
        
        
        WHERE id = :role_id
    """
    role_dict = updated_role.model_dump()
    role_dict.pop("password", None)
    role_dict.pop("id", None)
    values = {**role_dict, "role_id": role_id}

    async with database.transaction():
        cache_repository.remove_cache_entity(all_cache_key)
        cache_repository.remove_cache_entity(cache_key)

    return await database.execute(query, values)


##Sets a summary for a role
async def set_summary(role_id: int, summary: str) -> int:
    cache_key = f"role_{role_id}"
    query = f"""
        UPDATE {TABLE_NAME}
        SET role_summary = :role_summary
        WHERE id = :role_id
    """
    values = {
        "role_id": role_id,
        "role_summary": summary
    }
    async with database.transaction():
        result = await database.execute(query, values)
        cache_repository.remove_cache_entity(cache_key)
    return result




##Deletes a specific role by its id
async def delete_role(role_id: int):
    cache_key=f"role_{role_id}"

    query = f"DELETE FROM {TABLE_NAME} WHERE id = :role_id"
    await database.execute(query, {"role_id": role_id})

    cache_repository.remove_cache_entity(all_cache_key)
    cache_repository.remove_cache_entity(cache_key)
    return role_id



##Returns a role by its name
async def get_by_name(role_name: str) -> Optional[RoleResponse]:
    query = f"""
        SELECT * from {TABLE_NAME}
        WHERE role_name = :role_name;
    """
    row = await database.fetch_one(query, values={"role_name": role_name})
    if row is None:
        return None
    return build_a_role_by_row(row)
