from model.user_questionnaire_request import UserQuestionnaireRequest
from service import (role_service, user_service, actual_placements_service,
                     favorite_role_service, questionnaire_service, recommended_role_service)




## Receives a user id
## Fetches all products and the user's order history, formats them into a readable context
## Returns a dictionary containing the assistant context as a string

async def get_assistant_context(user_id: int):

    try:
        roles = await role_service.get_all() or []
    except Exception as e:
        print(f"[ERROR] Failed to fetch roles: {e}")
        roles = []

    roles_info = "ROLES CATALOG:\n"
    for r in roles:
        try:
            line = (f" {str(r.role_name)}, info about the role: {str(r.info)},"
                    f"is it combat role?: {r.combat_role}, it's min profile needed:{str(r.min_profile)} \n")

            roles_info += line
        except Exception as e:
            print(f"[ERROR] Failed role line: {r} | {e}")



    try:
        fav = await favorite_role_service.get_by_user_id(user_id) or []
    except Exception as e:
        print(f"[ERROR] Failed to fetch favorites: {e}")
        fav = []

    favorite_info = "FAVORITES ROLES:\n"
    for r in fav:
        try:
            name=f"Favorite role name: {r.role_name} \n"
            favorite_info += name
        except Exception as e:
            print(f"[ERROR] Failed favorite line: {r} | {e}")





    try:
        full_context = (
            "You are an expert shopping assistant. Your goal is to help users by providing technical data, "
            "general knowledge, and helpful suggestions regarding products in the catalog."
            " Use the information below:\n\n"
            f"{roles_info}\n"
            f"{favorite_info}\n"
            "Rules:\n- "
            "If asked about a product not listed, say we don't have it.\n"
            "If asked about orders, use the user history.\n"
            "If asked: provide average calorie counts, nutritional values, and dietary compatibility.\n"
            "If asked: suggest recipes, serving ideas, or practical use cases.\n"
            "Temp order is an open order.\n"
            "Be concise and polite."
        )
    except Exception as e:
        print(f"[ERROR] Failed to build full context: {e}")
        full_context = "No context available due to internal error."

    return {"context": full_context}




async def build_summary_text_by_id(q_id: int):
    questionnaire_info=""
    q = await questionnaire_service.get_full_questionnaire_by_id(q_id)
    try:
        user_id=q.user_id
        is_closed_base=q.is_closed_base
        is_combat_service=q.is_combat_service
        is_longer_service=q.is_longer_service
        is_leadership_ready=q.is_leadership_ready
        is_close_to_home=q.is_close_to_home
        is_gender_unit=q.is_gender_unit
        languages=q.languages
        interests=q.interests
        professional_background=q.professional_background
        motivation_score=q.motivation_score
        rank_friends_for_life=q.rank_friends_for_life
        rank_money=q.rank_money
        rank_profession_for_life=q.rank_friends_for_life
        rank_tech_knowledge=q.rank_tech_knowledge
        rank_physical_fitness=q.rank_physical_fitness

        user=await user_service.get_by_id(user_id)
        user_name=user.user_name

        rank = sorted([
            ("friends for life", rank_friends_for_life),
            ("money", rank_money),
            ("profession for life", rank_profession_for_life),
            ("tech knowledge", rank_tech_knowledge),
            ("physical fitness", rank_physical_fitness)
        ], key=lambda x: x[1], reverse=True)


        questionnaire_info+=f"""
        Name: {user_name},
        Do they want to serve in a combat role? {is_combat_service}
        Do they want to serve on a closed base? {is_closed_base}
        Do they want signing up for a longer service if needed: {is_longer_service}
        Do they want to be a commander or an officer? {is_leadership_ready}
        Do they want to serve close to home? {is_close_to_home}
        Do they want to serve in a one gender role? {is_gender_unit}
        
        They know this languages: {languages}
        They interested in those topics: {interests}
        They have a background knowledge about: {professional_background}
        Their motivation for serving between 1-5 is {motivation_score}
        
        among those things, they care the most about {rank[0][0]},
         than {rank[1][0]}, than {rank[2][0]}, than {rank[3][0]} and lastly {rank[4][0]}     
        """

    except Exception as e:
        print(f"[ERROR] Failed questionnaire for user {q.user_id} | {e}")

    try:
        full_context = (
            "You are recruiting people for the army,"
            "summarize the information about this person into the 3 most important lines"
            " to understand everything you need about him to choose a role for the army."
            "His name must be there and the things he can be useful to the army in"
            " and can help you choose a role that best suits him."
            f"Use the information below:\n {questionnaire_info}"
        )
    except Exception as e:
        print(f"[ERROR] Failed to build full context: {e}")
        full_context = "No context available due to internal error."

    return {"context": full_context}


async def build_summary_text_by_full(q: UserQuestionnaireRequest):
    questionnaire_info = ""
    try:
        user_id = q.user_id
        is_closed_base = q.is_closed_base
        is_combat_service = q.is_combat_service
        is_longer_service = q.is_longer_service
        is_leadership_ready = q.is_leadership_ready
        is_close_to_home = q.is_close_to_home
        is_gender_unit = q.is_gender_unit
        languages = q.languages
        interests = q.interests
        professional_background = q.professional_background
        motivation_score = q.motivation_score
        rank_friends_for_life = q.rank_friends_for_life
        rank_money = q.rank_money
        rank_profession_for_life = q.rank_friends_for_life
        rank_tech_knowledge = q.rank_tech_knowledge
        rank_physical_fitness = q.rank_physical_fitness

        user = await user_service.get_by_id(user_id)
        user_name = user.user_name

        rank = sorted([
            ("friends for life", rank_friends_for_life),
            ("money", rank_money),
            ("profession for life", rank_profession_for_life),
            ("tech knowledge", rank_tech_knowledge),
            ("physical fitness", rank_physical_fitness)
        ], key=lambda x: x[1], reverse=True)

        questionnaire_info += f"""
        Name: {user_name},
        Do they want to serve in a combat role? {is_combat_service}
        Do they want to serve on a closed base? {is_closed_base}
        Do they want signing up for a longer service if needed: {is_longer_service}
        Do they want to be a commander or an officer? {is_leadership_ready}
        Do they want to serve close to home? {is_close_to_home}
        Do they want to serve in a one gender role? {is_gender_unit}

        They know this languages: {languages}
        They interested in those topics: {interests}
        They have a background knowledge about: {professional_background}
        Their motivation for serving between 1-5 is {motivation_score}

        among those things, they care the most about {rank[0][0]},
         than {rank[1][0]}, than {rank[2][0]}, than {rank[3][0]} and lastly {rank[4][0]}     
        """

    except Exception as e:
        print(f"[ERROR] Failed questionnaire for user {q.user_id} | {e}")

    try:
        full_context = (
            "You are recruiting people for the army,"
            "summarize the information about this person into the 3 most important lines"
            " to understand everything you need about him to choose a role for the army."
            "His name must be there and the things he can be useful to the army in"
            " and can help you choose a role that best suits him."
            f"Use the information below:\n {questionnaire_info}"
        )
    except Exception as e:
        print(f"[ERROR] Failed to build full context: {e}")
        full_context = "No context available due to internal error."

    return {"context": full_context}
