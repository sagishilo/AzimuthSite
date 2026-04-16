from fastapi import APIRouter, HTTPException
from service import gpt_service
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
router = APIRouter(prefix="/gpt", tags=["gpt"])

##returns a full content according to the data
## gets -> user id (int)
## returns -> dict
@router.get("/content/{questionnaire_id}")
async def build_summary_text(questionnaire_id: int):
    try:
        content_string = await gpt_service.build_summary_text_by_id(questionnaire_id)
        return {"context": content_string}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
