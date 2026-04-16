from typing import List, Optional
from fastapi import APIRouter, HTTPException

from model.user_questionnaire import UserQuestionnaire
from model.user_questionnaire_request import UserQuestionnaireRequest
from model.user_questionnaire_response import UserQuestionnaireResponse
from service import questionnaire_service


router = APIRouter(prefix="/questionnaires", tags=["questionnaires"])


## Returns questionnaire summary by id
@router.get("/{questionnaire_id}/summary", response_model=UserQuestionnaireResponse)
async def get_questionnaire_summary(questionnaire_id: int):
    try:
        return await questionnaire_service.get_questionnaire_summary_by_id(questionnaire_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns full questionnaire by id
@router.get("/{questionnaire_id}", response_model=UserQuestionnaire)
async def get_full_questionnaire(questionnaire_id: int):
    try:
        return await questionnaire_service.get_full_questionnaire_by_id(questionnaire_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns all questionnaires
@router.get("/", response_model=List[UserQuestionnaireResponse])
async def get_all_questionnaires():
    try:
        return await questionnaire_service.get_all_questionnaires()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns all questionnaires by user
@router.get("/user/{user_id}", response_model=List[UserQuestionnaireResponse])
async def get_questionnaires_by_user(user_id: int):
    try:
        return await questionnaire_service.get_all_questionnaires_by_user(user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns latest questionnaire by user
@router.get("/user/{user_id}/latest", response_model=Optional[UserQuestionnaireResponse])
async def get_latest_questionnaire(user_id: int):
    try:
        return await questionnaire_service.get_latest_questionnaire_by_user(user_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Creates a new questionnaire (returns id)
@router.post("/", response_model=int)
async def create_questionnaire(req: UserQuestionnaireRequest):
    try:
        return await questionnaire_service.create_questionnaire(req)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))




## Updates questionnaire
@router.put("/{questionnaire_id}", response_model=int)
async def update_questionnaire(questionnaire_id: int, req: UserQuestionnaireRequest):
    try:
        return await questionnaire_service.update_questionnaire(questionnaire_id, req)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Deletes questionnaire
@router.delete("/{questionnaire_id}", response_model=int)
async def delete_questionnaire(questionnaire_id: int):
    try:
        return await questionnaire_service.delete_questionnaire(questionnaire_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


## Returns questionnaire summary by id
@router.get("/gpt_summary/{questionnaire_id}", response_model=str)
async def get_gpt_summary(questionnaire_id: int):
    try:
        return await questionnaire_service.generate_questionnaire_summary_by_id(questionnaire_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))