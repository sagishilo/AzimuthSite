from typing import List, Optional
from fastapi import APIRouter, HTTPException
from model.role_request import RoleRequest
from model.role_response import RoleResponse
from service import role_service


router = APIRouter(prefix="/roles", tags=["roles"])


## Returns role by id
@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(role_id: int):
    try:
        return await role_service.get_by_id(role_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns role by name
@router.get("/name/{role_name}", response_model=RoleResponse)
async def get_role_by_name(role_name: str):
    try:
        return await role_service.get_role_by_name(role_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns all roles
@router.get("/", response_model=List[RoleResponse])
async def get_all_roles():
    try:
        return await role_service.get_all()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Creates a new role
@router.post("/", response_model=int)
async def create_role(role: RoleRequest):
    try:
        return await role_service.create_role(role)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Creates new roles
@router.post("/one_shot/", response_model=List[int])
async def create_roles(roles: List[RoleRequest]):
    try:
        return await role_service.create_roles(roles)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))



## Updates an existing role
@router.put("/{role_id}", response_model=Optional[int])
async def update_role(role_id: int, updated_role: RoleRequest):
    try:
        return await role_service.update_role(role_id, updated_role)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

## Sets summaries for roles
@router.put("/set_summary/", response_model=bool)
async def set_summary(ids: List[int]):
    try:
        return await role_service.set_summaries(ids)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))




## Deletes a role and related data
@router.delete("/{role_id}", response_model=str)
async def delete_role(role_id: int):
    try:
        return await role_service.delete_role(role_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/gpt_summary/{role_id}", response_model=str)
async def get_gpt_summary(role_id: int):
    try:
        return await role_service.generate_role_summary_by_id(role_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))