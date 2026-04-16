from model.user_questionnaire_request import UserQuestionnaireRequest
from service import (role_service, user_service,favorite_role_service, questionnaire_service)




async def build_user_summary_text_base(q):
    questionnaire_info = ""
    try:
        user = await user_service.get_by_id(q.user_id)

        rank = sorted([
            ("friends for life", q.rank_friends_for_life),
            ("money", q.rank_money),
            ("profession for life", q.rank_profession_for_life),
            ("tech knowledge", q.rank_tech_knowledge),
            ("physical fitness", q.rank_physical_fitness)
        ], key=lambda x: x[1], reverse=True)

        questionnaire_info += f"""
                Name: {user.user_name},

                Do they want to serve in a combat role? {q.s_combat_service}
                Do they want to serve on a closed base? {q.is_closed_base}
                Do they want signing up for a longer service if needed: {q.is_longer_service}
                Do they want to be a commander or an officer? {q.is_leadership_ready}
                Do they want to serve close to home? {q.is_close_to_home}
                Do they want to serve in a one gender role? {q.is_gender_unit}

                They know this languages: {q.languages}
                They interested in those topics: {q.interests}
                They have a background knowledge about: {q.professional_background}
                Their motivation for serving between 1-5 is {q.motivation_score}

                among those things, they care the most about {rank[0][0]},
                than {rank[1][0]}, than {rank[2][0]}, than {rank[3][0]} and lastly {rank[4][0]}

                ===== USER RAW DATA =====
                Full name: {user.full_name}
                Address: {user.address}
                Sex: {user.sex}
                Profile: {user.profile}
                Defect section: {user.defect_section}

                Instructional score: {user.instructional_score}
                Command score: {user.command_score}
                Attention score: {user.attention_score}
                Technical operation score: {user.technical_operation_score}
                Human care score: {user.human_care_score}
                Investment & perseverance score: {user.investment_and_perseverance_score}
                Spatial perception score: {user.spatial_perception_score}
                Information processing score: {user.information_processing_score}
                Framework behavior score: {user.framework_behavior_score}
                Management & organization score: {user.management_and_organization_score}
                Teamwork score: {user.teamwork_score}
                Maturity score: {user.maturity_score}
                """

    except Exception as e:
        print(f"[ERROR] Failed questionnaire for user {q.user_id} | {e}")

    try:
        full_context = f"""
        You are an information extraction system for a military role matching platform.

        Your ONLY task is to convert messy, free-text questionnaire answers into a clean, structured JSON object.

        You MUST NOT:
        - Suggest military roles
        - Interpret personality
        - Add opinions (e.g. "motivated", "suitable", "would excel")
        - Rephrase in a storytelling style
        - Add any information not explicitly or clearly implied in the input

        You MUST:
        - Extract only factual or clearly implied attributes
        - Normalize similar meanings into consistent categories
        - Be deterministic and consistent
        - Prefer structured labels over free text

        ---

        IMPORTANT RULES:
        - If something is not mentioned → use null
        - Do NOT guess
        - Do NOT expand answers
        - Do NOT beautify text
        - Output MUST be valid JSON only

        ---

        NORMALIZED SCHEMA:

        {{
          "combat_preference": "combat | non_combat | unknown",
          "leadership_intent": true/false/null,
          "service_environment": "closed_base | open_base | no_preference | unknown",
          "distance_preference": "close_to_home | flexible | no_preference | unknown",
          "service_length_preference": "long | standard | no_preference | unknown",

          "languages": ["..."],
          "interests": ["logistics", "finance", "technology", "education", "other"],
          "professional_background": ["..."],

          "motivation_score": 1-5 or null,

          "social_preference": "high | medium | low | unknown",

          "priority_order": ["...", "...", "..."]
        }}

        ---

        EXAMPLE:

        INPUT:
        Name: Sagi
        Wants non combat role
        Interested in logistics and money management
        Wants to be officer or commander
        Prefers closed base
        Speaks English
        Motivation 5/5
        Cares most about logistics, then leadership, then social life

        OUTPUT:
        {{
          "combat_preference": "non_combat",
          "leadership_intent": true,
          "service_environment": "closed_base",
          "distance_preference": "unknown",
          "service_length_preference": "unknown",

          "languages": ["english"],
          "interests": ["logistics", "finance"],
          "professional_background": [],

          "motivation_score": 5,

          "social_preference": "high",

          "priority_order": ["logistics", "leadership", "social"]
        }}

        ---

        NOW PROCESS THIS INPUT:

        {questionnaire_info}
        """
    except Exception as e:
        print(f"[ERROR] Failed to build full context: {e}")
        full_context = "No context available due to internal error."

    return {"context": full_context}



async def build_summary_text_by_id(q_id: int):
    q = await questionnaire_service.get_full_questionnaire_by_id(q_id)
    return await build_user_summary_text_base(q)

async def build_summary_text_by_full(q: UserQuestionnaireRequest):
    return await build_user_summary_text_base(q)
