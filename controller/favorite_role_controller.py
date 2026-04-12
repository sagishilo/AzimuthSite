from typing import List
from fastapi import APIRouter, HTTPException

from model.favorite_role import FavoriteRole
from model.favorite_role_response import FavoriteRoleResponse
from service import favorite_role_service


router = APIRouter(prefix="/favorites", tags=["favorites"])


## Returns favorite by id
@router.get("/{fav_id}", response_model=FavoriteRole)
async def get_favorite(fav_id: int):
    try:
        return await favorite_role_service.get_by_id(fav_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns all favorites
@router.get("/", response_model=List[FavoriteRole])
async def get_all_favorites():
    try:
        return await favorite_role_service.get_all()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns favorites by user id
@router.get("/user/{user_id}", response_model=List[FavoriteRole])
async def get_favorites_by_user(user_id: int):
    try:
        return await favorite_role_service.get_by_user_id(user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns full favorites (with role details) by user
@router.get("/user/{user_id}/full", response_model=List[FavoriteRoleResponse])
async def get_full_favorites_by_user(user_id: int):
    try:
        return await favorite_role_service.get_full_favorites_by_user(user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Adds a role to favorites
@router.post("/", response_model=int)
async def add_to_favorites(favorite: FavoriteRole):
    try:
        return await favorite_role_service.add_to_favorites(favorite)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Removes favorite by user and role
@router.delete("/user/{user_id}/role/{role_id}", response_model=str)
async def remove_favorite(user_id: int, role_id: int):
    try:
        return await favorite_role_service.remove_favorite_by_user_and_role(user_id, role_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Deletes favorite by id
@router.delete("/{fav_id}", response_model=int)
async def delete_favorite(fav_id: int):
    try:
        return await favorite_role_service.delete_favorite_by_id(fav_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Checks if role is favorite for user
@router.get("/check", response_model=bool)
async def check_is_favorite(user_id: int, role_id: int):
    try:
        return await favorite_role_service.check_is_favorite(user_id, role_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))