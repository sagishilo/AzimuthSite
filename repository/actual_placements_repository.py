from typing import Optional, List
import json
from databases.interfaces import Record
from model.actual_placements import ActualPlacements
from model.actual_placements_response import ActualPlacementsResponse
from model.role_response import RoleResponse
from repository import cache_repository
from repository.database import database

TABLE_NAME = "actual_placements"

ALL_CACHE_KEY = "all_actual_placements"


def map_row_to_actual(row: Record) -> ActualPlacements:
    return ActualPlacements(
        id=row["id"],
        sex=row["sex"],
        profile=row["profile"],
        defect_section=row["defect_section"],
        instructional_score=row["instructional_score"],
        command_score=row["command_score"],
        attention_score=row["attention_score"],
        technical_operation_score=row["technical_operation_score"],
        human_care_score=row["human_care_score"],
        investment_and_perseverance_score=row["investment_and_perseverance_score"],
        spatial_perception_score=row["spatial_perception_score"],
        information_processing_score=row["information_processing_score"],
        framework_behavior_score=row["framework_behavior_score"],
        management_and_organization_score=row["management_and_organization_score"],
        teamwork_score=row["teamwork_score"],
        maturity_score=row["maturity_score"],
        placed_role_id=row["placed_role_id"],
        placement_year=row["placement_year"]
    )


def map_row_to_actual_response(row: Record) -> ActualPlacementsResponse:
    role = RoleResponse(
        id=row["role_id"],
        role_name=row["role_name"],
        info=row["info"],
        min_profile=row["min_profile"],
        close_base=row["close_base"],
        combat_role=row["combat_role"],
        location=row["location"],
        role_image_url=row["role_image_url"],
    )

    return ActualPlacementsResponse(
        id=row["id"],
        sex=row["sex"],
        profile=row["profile"],
        defect_section=row["defect_section"],
        instructional_score=row["instructional_score"],
        command_score=row["command_score"],
        attention_score=row["attention_score"],
        technical_operation_score=row["technical_operation_score"],
        human_care_score=row["human_care_score"],
        investment_and_perseverance_score=row["investment_and_perseverance_score"],
        spatial_perception_score=row["spatial_perception_score"],
        information_processing_score=row["information_processing_score"],
        framework_behavior_score=row["framework_behavior_score"],
        management_and_organization_score=row["management_and_organization_score"],
        teamwork_score=row["teamwork_score"],
        maturity_score=row["maturity_score"],
        placement_year=row["placement_year"],
        placed_role=role
    )


async def get_by_id_full(ap_id: int) -> Optional[ActualPlacementsResponse]:
    cache_key = f"actual_{ap_id}"

    if cache_repository.is_key_exists(cache_key):
        data = json.loads(cache_repository.get_cache_entity(cache_key))
        return ActualPlacementsResponse(**data)

    query = f"""
        SELECT 
            ap.*,
            r.id AS role_id,
            r.role_name,
            r.info,
            r.min_profile,
            r.close_base,
            r.combat_role,
            r.location,
            r.role_image_url

        FROM {TABLE_NAME} ap
        JOIN role r ON ap.placed_role_id = r.id
        WHERE ap.id =:ap_id

    """
    row = await database.fetch_one(query, {"ap_id": ap_id})
    if not row:
        return None
    ap = map_row_to_actual_response(row)
    cache_repository.create_cache_entity(
        cache_key,
        json.dumps(ap.model_dump(mode="json"))
    )
    return ap


async def get_all() -> List[ActualPlacements]:
    if cache_repository.is_key_exists(ALL_CACHE_KEY):
        data = json.loads(cache_repository.get_cache_entity(ALL_CACHE_KEY))
        return [ActualPlacements(**item) for item in data]

    query = f"SELECT * FROM {TABLE_NAME}"
    rows = await database.fetch_all(query)
    results = [map_row_to_actual(row) for row in rows]
    cache_repository.create_cache_entity(
        ALL_CACHE_KEY,
        json.dumps([r.model_dump() for r in results])
    )
    return results



async def get_all_full() -> List[ActualPlacementsResponse]:
    query = f"""
        SELECT 
            ap.*,
            r.id AS role_id,
            r.role_name,
            r.info,
            r.min_profile,
            r.close_base,
            r.combat_role,
            r.location,
            r.role_image_url

        FROM {TABLE_NAME} ap
        JOIN role r ON ap.placed_role_id = r.id
    """
    rows = await database.fetch_all(query)
    return [map_row_to_actual_response(row) for row in rows]



async def create(ap: ActualPlacements) -> int:
    query = f"""
        INSERT INTO {TABLE_NAME} (
            sex, profile, defect_section,
            instructional_score, command_score, attention_score,
            technical_operation_score, human_care_score,
            investment_and_perseverance_score,
            spatial_perception_score, information_processing_score,
            framework_behavior_score, management_and_organization_score,
            teamwork_score, maturity_score,
            placed_role_id, placement_year
        )
        VALUES (
            :sex, :profile, :defect_section,
            :instructional_score, :command_score, :attention_score,
            :technical_operation_score, :human_care_score,
            :investment_and_perseverance_score,
            :spatial_perception_score, :information_processing_score,
            :framework_behavior_score, :management_and_organization_score,
            :teamwork_score, :maturity_score,
            :placed_role_id, :placement_year
        )
    """
    values = ap.model_dump(exclude={"id"})
    await database.execute(query, values)
    row = await database.fetch_one("SELECT LAST_INSERT_ID() AS id")
    cache_repository.remove_cache_entity(ALL_CACHE_KEY)

    return row["id"]


async def delete(item_id: int) -> int:
    query = f"DELETE FROM {TABLE_NAME} WHERE id = :item_id"
    await database.execute(query, {"item_id": item_id})

    cache_repository.remove_cache_entity(ALL_CACHE_KEY)
    cache_repository.remove_cache_entity(f"actual_{item_id}")
    return item_id


async def get_dataset_for_ml():
    query = f"""
        SELECT 
            sex,
            profile,
            instructional_score,
            command_score,
            attention_score,
            technical_operation_score,
            human_care_score,
            investment_and_perseverance_score,
            spatial_perception_score,
            information_processing_score,
            framework_behavior_score,
            management_and_organization_score,
            teamwork_score,
            maturity_score,
            placed_role_id
        FROM {TABLE_NAME}
    """

    rows = await database.fetch_all(query)

    X = []
    y = []

    for row in rows:
        X.append([
            row["profile"],
            row["instructional_score"],
            row["command_score"],
            row["attention_score"],
            row["technical_operation_score"],
            row["human_care_score"],
            row["investment_and_perseverance_score"],
            row["spatial_perception_score"],
            row["information_processing_score"],
            row["framework_behavior_score"],
            row["management_and_organization_score"],
            row["teamwork_score"],
            row["maturity_score"],
        ])

        y.append(row["placed_role_id"])

    return X, y