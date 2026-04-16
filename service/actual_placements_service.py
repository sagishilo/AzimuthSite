from typing import List, Tuple
from model.actual_placements import ActualPlacements
from model.actual_placements_response import ActualPlacementsResponse
from model.exceptions import CustomExceptions
from repository import actual_placements_repository
from repository.database import database
from service import role_service

ex = CustomExceptions()


async def get_by_id(ap_id: int) -> ActualPlacementsResponse:
    item = await actual_placements_repository.get_by_id_full(ap_id)
    if not item:
        raise ex.placement_not_found_exception()
    return item


async def get_all_placements() -> List[ActualPlacements]:
    return await actual_placements_repository.get_all()


async def get_all_placements_full() -> List[ActualPlacementsResponse]:
    return await actual_placements_repository.get_all_full()


async def create_placement(new_placement: ActualPlacements) -> int:
    if new_placement.placement_year < 2000:
        raise ex.bad_request_exception("Placement year must be valid")
    role=await role_service.get_by_id(new_placement.placed_role_id)
    if not role:
        raise ex.role_not_found_exception()
    async with database.transaction():
        new_id = await actual_placements_repository.create(new_placement)
        return new_id


async def create_placements(new_placements: List[ActualPlacements]) -> List[int]:
    ids=[]
    for p in new_placements:
        if p.placement_year < 2000:
            raise ex.bad_request_exception("Placement year must be valid")
        role=await role_service.get_by_id(p.placed_role_id)
        if not role:
            raise ex.role_not_found_exception()
        async with database.transaction():
            new_id = await actual_placements_repository.create(p)
            ids.append(new_id)
    return ids




async def delete_placement(ap_id: int) -> str:
    existing = await actual_placements_repository.get_by_id_full(ap_id)
    if not existing:
        raise ex.placement_not_found_exception()

    await actual_placements_repository.delete(ap_id)
    return f"Placement record {ap_id} has been deleted"


async def get_ml_training_data() -> Tuple[List[List[float]], List[int]]:

    X, y = await actual_placements_repository.get_dataset_for_ml()

    if not X or len(X) == 0:
        raise ex.bad_request_exception("Not enough data to train the model")
    return X, y


async def get_placement_stats_by_role() -> dict:
    all_placements = await actual_placements_repository.get_all_full()
    stats = {}

    for p in all_placements:
        role_name = p.placed_role.role_name
        stats[role_name] = stats.get(role_name, 0) + 1
    return stats