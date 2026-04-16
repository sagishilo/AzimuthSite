from typing import List, Tuple
from fastapi import APIRouter, HTTPException
from model.actual_placements import ActualPlacements
from model.actual_placements_response import ActualPlacementsResponse
from service import actual_placements_service


router = APIRouter(prefix="/placements", tags=["placements"])


## Returns placement by id
@router.get("/{ap_id}", response_model=ActualPlacementsResponse)
async def get_placement(ap_id: int):
    try:
        return await actual_placements_service.get_by_id(ap_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns all placements (basic)
@router.get("/", response_model=List[ActualPlacements])
async def get_all_placements():
    try:
        return await actual_placements_service.get_all_placements()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns all placements with full data
@router.get("/full/", response_model=List[ActualPlacementsResponse])
async def get_all_placements_full():
    try:
        return await actual_placements_service.get_all_placements_full()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Creates a new placement
@router.post("/", response_model=int)
async def create_placement(placement: ActualPlacements):
    try:
        return await actual_placements_service.create_placement(placement)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))



## Creates new placements
@router.post("/one_shot/", response_model=List[int])
async def create_placement(placements: List[ActualPlacements]):
    try:
        return await actual_placements_service.create_placements(placements)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

## Deletes a placement
@router.delete("/{ap_id}", response_model=str)
async def delete_placement(ap_id: int):
    try:
        return await actual_placements_service.delete_placement(ap_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns ML training data
@router.get("/ml/data", response_model=Tuple[List[List[float]], List[int]])
async def get_ml_training_data():
    try:
        return await actual_placements_service.get_ml_training_data()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns placement stats grouped by role
@router.get("/stats/roles", response_model=dict)
async def get_placement_stats_by_role():
    try:
        return await actual_placements_service.get_placement_stats_by_role()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))