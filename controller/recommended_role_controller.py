from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, HTTPException

from model.recommended_role import RecommendedRole
from model.recommended_role_response import RecommendedRoleResponse
from service import recommended_role_service


router = APIRouter(prefix="/recommended", tags=["recommended"])


## Returns recommended role by id
@router.get("/{rec_id}", response_model=RecommendedRoleResponse)
async def get_recommended_role(rec_id: int):
    try:
        return await recommended_role_service.get_recommended_role_by_id(rec_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns all recommended roles
@router.get("/", response_model=List[RecommendedRoleResponse])
async def get_all_recommended_roles():
    try:
        return await recommended_role_service.get_all_recommended_roles()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns recommended roles by user
@router.get("/user/{user_id}", response_model=List[RecommendedRoleResponse])
async def get_recommended_roles_by_user(user_id: int):
    try:
        return await recommended_role_service.get_recommended_roles_by_user(user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns recommended roles by questionnaire
@router.get("/questionnaire/{questionnaire_id}", response_model=List[RecommendedRoleResponse])
async def get_recommended_roles_by_questionnaire(questionnaire_id: int):
    try:
        return await recommended_role_service.get_recommended_roles_by_questionnaire(questionnaire_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Creates a recommended role
@router.post("/", response_model=int)
async def create_recommended_role(new_rec: RecommendedRole):
    try:
        return await recommended_role_service.create_recommended_role(new_rec)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Updates recommended role
@router.put("/{rec_id}", response_model=Optional[int])
async def update_recommended_role(rec_id: int, updated: RecommendedRole):
    try:
        return await recommended_role_service.update_recommended_role(rec_id, updated)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Deletes recommended role by id
@router.delete("/{rec_id}", response_model=int)
async def delete_recommended_role(rec_id: int):
    try:
        return await recommended_role_service.delete_recommended_role(rec_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Deletes all recommended roles for a user
@router.delete("/user/{user_id}", response_model=str)
async def delete_recommended_roles_by_user(user_id: int):
    try:
        await recommended_role_service.delete_recommended_roles_by_user(user_id)
        return f"All recommended roles deleted for user {user_id}"
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))