# utils.py

import json
import re
import requests

def calculate_metrics(profile):
    """
    Calculates BMI, BMR, TDEE, Target Calories, and Macros.
    Returns a dictionary of metrics if successful, or None if required parameters are missing or invalid.
    """
    try:
        age = int(profile.get("age"))
        gender = str(profile.get("gender")).strip().lower()
        height = float(profile.get("height_cm"))
        weight = float(profile.get("weight_kg"))
        activity_level = str(profile.get("activity_level")).strip().lower()
        goal_type = str(profile.get("goal_type")).strip().lower()
    except (ValueError, TypeError):
        return None

    # 1. BMI Calculation
    height_m = height / 100.0
    bmi = weight / (height_m ** 2)

    # 2. BMR Calculation (Mifflin-St Jeor)
    if "female" in gender or gender == "f":
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    else:  # Default to Male if unspecified or male
        bmr = 10 * weight + 6.25 * height - 5 * age + 5

    # 3. TDEE Calculation (Activity Level Multiplier)
    activity_multipliers = {
        "sedentary": 1.2,
        "lightly active": 1.375,
        "moderately active": 1.55,
        "very active": 1.725
    }
    multiplier = activity_multipliers.get(activity_level, 1.2)
    tdee = bmr * multiplier

    # 4. Daily Calorie Target
    if "fat loss" in goal_type:
        target_calories = tdee - 500
    elif "muscle gain" in goal_type:
        target_calories = tdee + 300
    else:  # Body Recomposition
        target_calories = tdee - 100

    # Ensure target calories is at a safe minimum (e.g., 1200 kcal)
    target_calories = max(target_calories, 1200)

    # 5. Macro Requirements
    # Protein: 2.0g per kg of bodyweight
    protein_g = weight * 2.0
    protein_kcal = protein_g * 4

    # If protein intake is more than 45% of total target calories, cap it at 40% of calories
    if protein_kcal > (target_calories * 0.45):
        protein_kcal = target_calories * 0.40
        protein_g = protein_kcal / 4

    # Fat: 25% of target calories
    fat_kcal = target_calories * 0.25
    fat_g = fat_kcal / 9

    # Carbohydrates: Remaining calories
    carb_kcal = target_calories - protein_kcal - fat_kcal
    carb_g = max(carb_kcal / 4, 20.0) # Ensure a minimum of 20g carbs for safety
    carb_kcal = carb_g * 4

    # Recalculate final calorie target to reflect macro rounding
    final_calories = protein_kcal + fat_kcal + carb_kcal

    # 6. Hydration target (35ml per kg + activity bonus)
    water_liters = weight * 0.035
    if "moderately active" in activity_level:
        water_liters += 0.5
    elif "very active" in activity_level:
        water_liters += 1.0
    water_liters = round(water_liters, 1)

    return {
        "bmi": round(bmi, 1),
        "bmr": round(bmr, 0),
        "tdee": round(tdee, 0),
        "target_calories": round(final_calories, 0),
        "protein_g": round(protein_g, 0),
        "protein_kcal": round(protein_kcal, 0),
        "fat_g": round(fat_g, 0),
        "fat_kcal": round(fat_kcal, 0),
        "carb_g": round(carb_g, 0),
        "carb_kcal": round(carb_kcal, 0),
        "water_liters": water_liters
    }

def call_ollama(prompt, system_prompt, model="llama3", host="http://localhost:11434", force_json=False):
    """
    Makes a post request to the local Ollama API.
    """
    url = f"{host}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False,
        "options": {
            "temperature": 0.2 if force_json else 0.7
        }
    }
    if force_json:
        payload["format"] = "json"

    try:
        response = requests.post(url, json=payload, timeout=90)
        response.raise_for_status()
        result_json = response.json()
        return result_json.get("response", "")
    except requests.exceptions.RequestException as e:
        raise ConnectionError(
            f"Could not connect to Ollama at {host}. Make sure Ollama is running and server is active. Error: {e}"
        )

def extract_profile_data(user_message, chat_history, current_profile, model="llama3", host="http://localhost:11434"):
    """
    Sends the user message and profile state to Ollama to extract any new fields and generate the response.
    """
    from prompts import ASSESSMENT_SYSTEM_PROMPT

    # Format the current profile state for the prompt
    profile_state_str = json.dumps(current_profile, indent=2)

    # Format recent chat history (last 6 messages) for context
    history_str = ""
    for msg in chat_history[-6:]:
        role = "User" if msg["role"] == "user" else "FITCOACH AI"
        history_str += f"{role}: {msg['content']}\n"

    prompt = f"""
Current collected profile state:
{profile_state_str}

Recent Chat History:
{history_str}
User's Latest Message: "{user_message}"

Review the latest user message and the chat history. Extract any newly provided information that maps to the profile fields.
Return the updated extracted information (only the new changes) and your friendly response. Remember to format the entire output as a single valid JSON object.
"""

    try:
        raw_response = call_ollama(prompt, ASSESSMENT_SYSTEM_PROMPT, model, host, force_json=True)
        # Attempt to parse the JSON output
        parsed = json.loads(raw_response)
        
        extracted_info = parsed.get("extracted_info", {})
        response_text = parsed.get("response", "")
        
        # Clean and standardise key values
        cleaned_info = {}
        for k, v in extracted_info.items():
            if v is None or v == "" or str(v).lower() == "none":
                continue
            cleaned_info[k] = v
            
        return cleaned_info, response_text
    except Exception as e:
        # Fallback parsing in case JSON is wrapped in code blocks or slightly malformed
        try:
            # Try finding a JSON block using regex
            match = re.search(r"\{.*\}", raw_response, re.DOTALL)
            if match:
                parsed = json.loads(match.group(0))
                return parsed.get("extracted_info", {}), parsed.get("response", "")
        except Exception:
            pass
            
        # Hard fallback if we cannot parse anything: treat raw_response as text response, no extractions
        clean_text = re.sub(r"```json|```", "", raw_response).strip()
        return {}, clean_text
