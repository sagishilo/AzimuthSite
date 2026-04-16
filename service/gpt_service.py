from model.role_response import RoleResponse
from model.user_questionnaire_request import UserQuestionnaireRequest
from service import (role_service, user_service, questionnaire_service)




async def build_questionnaire_summary_text_base(q):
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
    return await build_questionnaire_summary_text_base(q)

async def build_summary_text_by_full(q: UserQuestionnaireRequest):
    return await build_questionnaire_summary_text_base(q)







async def build_role_summary_text_base(role_id: int):
    r= await role_service.get_by_id(role_id)
    role_info = ""
    try:
        role_info += f"""

                Role name: {r.role_name}
                Information about the part: {r.info}
                The minimum profile require to this role is {r.min_profile}
                Is this role served in closed base? {r.close_base}
                Is this role is a combat role? {r.combat_role}
                This role located in {r.location}
                """

    except Exception as e:
        print(f"[ERROR] Failed summary for {r.role_name} | {e}")

    try:
        full_context = f"""
            You are a military role analyzer.
            Your task is to convert the given role information into a structured JSON object for matching against user profiles.
            You must extract information ONLY from the provided input. Do not assume or invent missing data.
            If structured fields and description conflict, structured fields override text.
            Return ONLY valid JSON.
            Output schema:
            {{
              "role_name": string,
              "unit_name": string,
              "role_type": "combat" | "support" | "technical" | "intelligence" | "logistics" | "medical" | "other",
              "combat_level": number,
              "minimum_profile": number | null,
              "location_type": "closed_base" | "open_base" | "mixed" | "unknown",
              "physical_demand": number,
              "technical_demand": number,
              "leadership_demand": number,
              "stress_level": number,
              "training_length_months": number | null,
              "commitment_level": "low" | "medium" | "high",
              "requirements": [string],
              "nice_to_have": [string],
              "training": [string],
              "service_description": string,
              "keywords": [string],
              "suitability_tags": [string]
            }}
            
            Scoring rules (VERY IMPORTANT):
            - 0 = not required at all
            - 1 = minimal requirement
            - 2 = low requirement
            - 3 = moderate / common requirement
            - 4 = high requirement
            - 5 = critical / defining characteristic of the role
            
            Classification rules:
            - combat_level: how central combat is to the role
            - physical_demand: physical intensity required
            - technical_demand: level of technical skill required
            - leadership_demand: need for command/management
            - stress_level: operational pressure and risk level
            
            Extraction rules:
            - requirements = mandatory entry conditions (e.g. "Profile 97", "Day Sayeret")
            - nice_to_have = preferred but not mandatory requirements
            - training = split into separate items (e.g. "Combat medic course", "Parachuting course")
            - keywords = operational + domain concepts (e.g. "search and rescue", "Air Force", "special operations")
            - service_description = max 3 sentences, concise and factual
            - unit_name = specific military unit (e.g. 669)
            
            Role input:
            {role_info}
            """

    except Exception as e:
        print(f"[ERROR] Failed to build full context: {e}")
        full_context = "No context available due to internal error."

    return {"context": full_context}
