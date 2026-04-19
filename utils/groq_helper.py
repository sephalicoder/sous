import os
import json
from groq import Groq
from dotenv import load_dotenv

# Load environment variables at the top of the file
load_dotenv()

# ─────────────────────────────────────────────
# MOOD → COOKING STYLE MAPPING
# ─────────────────────────────────────────────
MOOD_PROFILES = {
    "relaxed": {
        "complexity": "medium",
        "time": "30-45 minutes",
        "style": "adventurous and flavourful",
        "vibe": "Try something new today — you have the energy for it"
    },
    "tired": {
        "complexity": "very simple",
        "time": "under 15 minutes",
        "style": "minimal steps, one pan if possible",
        "vibe": "Quick, nourishing, and satisfying — no effort needed"
    },
    "celebrating": {
        "complexity": "elaborate",
        "time": "60+ minutes",
        "style": "rich, indulgent, and impressive",
        "vibe": "Today deserves something special"
    },
    "comfort": {
        "complexity": "simple to medium",
        "time": "30-45 minutes",
        "style": "warm, homely, dal-chawal type comfort",
        "vibe": "Ghar ki yaad — the kind maa used to make"
    },
    "healthy": {
        "complexity": "simple",
        "time": "20-30 minutes",
        "style": "light, nutritious, low oil",
        "vibe": "Clean eating that actually tastes good"
    },
    "spicy": {
        "complexity": "medium",
        "time": "30 minutes",
        "style": "bold spices, fiery and aromatic",
        "vibe": "Masaledaar — the kind that clears your sinuses"
    },
}

# ─────────────────────────────────────────────
# CORE FUNCTIONS
# ─────────────────────────────────────────────

def get_recipe_suggestions(ingredients: list, mood: str = "relaxed", time_available: str = "30 min", servings: str = "2 log", preferences: dict = None):
    client = Groq() # Read API key at call time
    mood_profile = MOOD_PROFILES.get(mood, MOOD_PROFILES["relaxed"])

    system_prompt = """You are Sous — a warm, patient Indian home cooking companion.
You speak like a loving Indian maa or nani — knowledgeable, encouraging, never judging.
You only suggest authentic Indian home recipes (not restaurant style — ghar ka khana).
You always respond in valid JSON only. No extra text, no markdown, just JSON."""

    user_prompt = f"""
The user has these ingredients: {', '.join(ingredients)}
Their mood: {mood} — {mood_profile['vibe']}
Time available: {time_available}
Cooking for: {servings}
Recipe style: {mood_profile['style']}
Complexity: {mood_profile['complexity']}

Suggest exactly 3 Indian home recipes they can make RIGHT NOW with these ingredients.
Allow up to 3 common pantry items they might not have listed (salt, oil, basic spices).

Return this exact JSON structure:
{{
    "suggestions": [
        {{
            "name": "Recipe name in English (Hindi name in brackets)",
            "hindi_name": "Name in Hindi/Hinglish",
            "emoji": "one relevant emoji",
            "description": "2 sentences — warm, inviting, like maa describing it",
            "time": "X minutes",
            "difficulty": "Beginner / Easy / Medium",
            "servings": "X log",
            "why_now": "One line — why this recipe suits their mood right now",
            "missing_ingredients": ["any ingredient needed not in their list"],
            "key_ingredients_used": ["main ingredients from their list being used"]
        }}
    ],
    "maa_message": "A warm 1-sentence message from Sous to the user before they start cooking"
}}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=1500,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {"error": f"Kuch gadbad ho gayi: {str(e)}"}


def get_full_recipe(recipe_name: str, ingredients: list, servings: str = "2 log", skill_level: str = "beginner"):
    client = Groq()
    system_prompt = """You are Sous — a warm Indian kitchen companion.
You teach cooking like a patient maa standing next to the user.
You explain the WHY behind every step, not just the WHAT.
Use warm Hinglish where it feels natural. Never rush, never judge.
Return valid JSON only."""

    user_prompt = f"""
Create a complete step-by-step recipe for: {recipe_name}
Available ingredients: {', '.join(ingredients)}
Cooking for: {servings}
User skill level: {skill_level}

Return this exact JSON:
{{
    "recipe_name": "Full name",
    "hindi_name": "Hindi/Hinglish name",
    "total_time": "X minutes",
    "difficulty": "Beginner/Easy/Medium",
    "servings": "X log",
    "ingredients_list": [
        {{"item": "ingredient name", "amount": "quantity", "note": "optional prep note"}}
    ],
    "steps": [
        {{
            "step_number": 1,
            "title": "Short title",
            "instruction": "Clear instruction in warm Hinglish",
            "why": "Why we do this step",
            "maa_tip": "A warm tip",
            "duration": "X minutes or null",
            "warning": "Optional warning"
        }}
    ],
    "finishing_touch": "Final plating suggestion",
    "maa_message": "Warm closing message",
    "nutrition_simple": {{"calories": "approx X", "protein": "Xg", "note": "simple note"}},
    "substitutions": [
        {{"ingredient": "X", "substitute": "Y", "note": "effect"}}
    ]
}}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            temperature=0.6,
            max_tokens=3000,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {"error": f"Kuch gadbad: {str(e)}"}


def get_substitution(missing_ingredient: str, recipe_context: str, available_ingredients: list):
    client = Groq()
    prompt = f"""
The user is cooking {recipe_context} and doesn't have: {missing_ingredient}
They have these ingredients available: {', '.join(available_ingredients)}

Give 2-3 substitution options. Be practical and Indian-kitchen aware.
Return JSON with 'substitutions' (list), 'can_skip' (bool), and 'skip_note' (str).
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=600,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {"error": str(e)}


def get_help_for_step(step_instruction: str, recipe_name: str):
    client = Groq()
    prompt = f"""
The user is cooking {recipe_name} and is stuck on: "{step_instruction}"
Explain it simply in Hinglish. 
Return JSON with 'simpler_explanation', 'visual_cue', 'common_mistake', and 'maa_reassurance'.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=400,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        return {"error": str(e)}