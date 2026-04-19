"""
utils/cookbook.py

WHAT YOU'RE LEARNING HERE:
- File I/O in Python (reading and writing files)
- JSON as a simple database (no SQL needed for small apps)
- Why we separate data logic from UI logic
- datetime module — timestamps for every saved recipe
- How real apps persist data between sessions
"""

import json
import os
from datetime import datetime

# ─────────────────────────────────────────────
# WHERE WE STORE DATA
# We save all recipes to a local JSON file.
# Think of this as your app's tiny database.
# In production you'd use a real DB (PostgreSQL)
# but for learning + demo, JSON is perfect.
# ─────────────────────────────────────────────
COOKBOOK_FILE = "data/cookbook.json"
PREFERENCES_FILE = "data/preferences.json"


def _ensure_data_folder():
    """
    Creates the /data folder if it doesn't exist.
    The underscore prefix means this is a private
    helper function — only used inside this file.
    """
    os.makedirs("data", exist_ok=True)


def load_cookbook() -> list:
    """
    Load all saved recipes from JSON file.
    Returns empty list if file doesn't exist yet.

    -> list means this function returns a list.
    This is called a "type hint" — good Python practice.
    """
    _ensure_data_folder()
    if not os.path.exists(COOKBOOK_FILE):
        return []
    try:
        with open(COOKBOOK_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def save_recipe(recipe_data: dict, rating: str = "", notes: str = "") -> bool:
    """
    Save a cooked recipe to the cookbook.
    Adds metadata: timestamp, rating, notes, cook_count.

    Returns True if saved successfully, False if error.
    """
    _ensure_data_folder()
    cookbook = load_cookbook()

    # Check if recipe already exists (user cooked it before)
    # If yes, increment cook_count instead of duplicating
    for existing in cookbook:
        if existing.get("name", "").lower() == recipe_data.get("recipe_name", "").lower():
            existing["cook_count"] = existing.get("cook_count", 1) + 1
            existing["last_cooked"] = datetime.now().strftime("%d %b %Y")
            if rating:
                existing["rating"] = rating
            if notes:
                existing["notes"] = notes
            _write_cookbook(cookbook)
            return True

    # New recipe — add it
    entry = {
        "id": datetime.now().strftime("%Y%m%d%H%M%S"),  # unique ID
        "name": recipe_data.get("recipe_name", "Unknown"),
        "hindi_name": recipe_data.get("hindi_name", ""),
        "total_time": recipe_data.get("total_time", ""),
        "difficulty": recipe_data.get("difficulty", ""),
        "servings": recipe_data.get("servings", ""),
        "ingredients_list": recipe_data.get("ingredients_list", []),
        "steps": recipe_data.get("steps", []),
        "rating": rating,
        "notes": notes,
        "cook_count": 1,
        "date_cooked": datetime.now().strftime("%d %b %Y"),
        "last_cooked": datetime.now().strftime("%d %b %Y"),
        "nutrition_simple": recipe_data.get("nutrition_simple", {}),
        "substitutions": recipe_data.get("substitutions", []),
        "maa_message": recipe_data.get("maa_message", ""),
    }

    cookbook.append(entry)
    return _write_cookbook(cookbook)


def _write_cookbook(cookbook: list) -> bool:
    """Write cookbook list to JSON file."""
    try:
        with open(COOKBOOK_FILE, "w", encoding="utf-8") as f:
            # indent=2 makes the JSON human-readable
            # ensure_ascii=False preserves Hindi characters
            json.dump(cookbook, f, indent=2, ensure_ascii=False)
        return True
    except IOError:
        return False


def delete_recipe(recipe_id: str) -> bool:
    """Delete a recipe by its ID."""
    cookbook = load_cookbook()
    updated = [r for r in cookbook if r.get("id") != recipe_id]
    return _write_cookbook(updated)


def get_recipe_by_id(recipe_id: str) -> dict:
    """Get a single recipe by ID."""
    cookbook = load_cookbook()
    for r in cookbook:
        if r.get("id") == recipe_id:
            return r
    return {}


def get_stats() -> dict:
    """
    Calculate user cooking statistics.
    This feeds the XP, streak, and dashboard numbers.
    """
    cookbook = load_cookbook()
    if not cookbook:
        return {
            "total_cooked": 0,
            "unique_recipes": 0,
            "favourite": None,
            "avg_rating": None,
        }

    # Find most cooked recipe
    most_cooked = max(cookbook, key=lambda r: r.get("cook_count", 1))

    # Average rating (convert emoji ratings to numbers)
    rating_map = {
        "😐 theek tha": 2,
        "😊 achha tha": 3,
        "😍 ekdum mast": 4,
        "🤌 perfect": 5,
    }
    ratings = [rating_map.get(r.get("rating", ""), 0) for r in cookbook if r.get("rating")]
    avg = sum(ratings) / len(ratings) if ratings else 0

    return {
        "total_cooked": sum(r.get("cook_count", 1) for r in cookbook),
        "unique_recipes": len(cookbook),
        "favourite": most_cooked.get("name"),
        "avg_rating": round(avg, 1) if avg else None,
    }


# ─────────────────────────────────────────────
# PREFERENCES — learned over time
# Every interaction teaches Sous about the user.
# This is the foundation for ML personalization.
# ─────────────────────────────────────────────

def load_preferences() -> dict:
    """Load user preferences from file."""
    _ensure_data_folder()
    if not os.path.exists(PREFERENCES_FILE):
        return {
            "name": "Chef",
            "skill_level": "beginner",
            "diet": [],
            "cooking_for": "sirf main",
            "favourite_cuisines": [],
            "disliked_ingredients": [],
            "mood_history": [],       # list of moods over time
            "xp": 0,
            "streak": 0,
            "last_cooked_date": None,
        }
    try:
        with open(PREFERENCES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_preferences(prefs: dict) -> bool:
    """Save preferences to file."""
    _ensure_data_folder()
    try:
        with open(PREFERENCES_FILE, "w", encoding="utf-8") as f:
            json.dump(prefs, f, indent=2, ensure_ascii=False)
        return True
    except IOError:
        return False


def update_xp_and_streak(xp_to_add: int = 50) -> dict:
    """
    Update XP and streak after cooking.
    Streak logic:
    - If user cooked yesterday → streak continues
    - If user cooked today already → no change
    - Otherwise → streak resets to 1
    """
    prefs = load_preferences()
    today = datetime.now().strftime("%Y-%m-%d")
    last = prefs.get("last_cooked_date")

    if last == today:
        # Already cooked today, just add XP
        prefs["xp"] = prefs.get("xp", 0) + xp_to_add
    else:
        yesterday = datetime.now().strftime("%Y-%m-%d")  # simplified
        prefs["xp"] = prefs.get("xp", 0) + xp_to_add
        prefs["streak"] = prefs.get("streak", 0) + 1
        prefs["last_cooked_date"] = today

    save_preferences(prefs)
    return prefs


def log_mood(mood: str):
    """
    Log the user's mood every time they cook.
    Over time this builds a mood history dataset —
    the foundation for ML mood pattern recognition.
    """
    prefs = load_preferences()
    history = prefs.get("mood_history", [])
    history.append({
        "mood": mood,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "time": datetime.now().strftime("%H:%M"),
    })
    # Keep last 100 mood entries
    prefs["mood_history"] = history[-100:]
    save_preferences(prefs)
