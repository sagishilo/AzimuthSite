from fastapi import FastAPI
from controller.user_controller import router as user_router
from controller.actual_placements_controller import router as actual_placements_router
from controller.favorite_role_controller import router as favorite_role_router
from controller.questionnaire_controller import router as questionnaire_router
from controller.recommended_role_controller import router as recommended_role_router
from controller.role_controller import router as role_router
from controller.gpt_controller import router as gpt_router




from repository.database import database

app=FastAPI()

@app.on_event("startup")
async def startup(): ##async - every line happens without waiting the lone before to finish
    await database.connect() ##await - forces the def to wait until the line finished

@app.on_event("shutdown")
async def shutdown():
    await database.disconnect()


@app.get("/ping")
def ping():
    return {"message": "pong"}

app.include_router(user_router)
app.include_router(actual_placements_router)
app.include_router(favorite_role_router)
app.include_router(questionnaire_router)
app.include_router(recommended_role_router)
app.include_router(role_router)
app.include_router(gpt_router)



