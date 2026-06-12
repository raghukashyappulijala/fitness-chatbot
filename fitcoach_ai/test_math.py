# test_math.py

from utils import calculate_metrics

def test_male_fat_loss():
    profile = {
        "age": 30,
        "gender": "Male",
        "height_cm": 180,
        "weight_kg": 80,
        "activity_level": "Moderately Active",
        "goal_type": "Fat Loss",
        "workout_experience": "Intermediate"
    }
    
    metrics = calculate_metrics(profile)
    assert metrics is not None, "Metrics calculation failed for male profile"
    
    # Expected BMR: 10*80 + 6.25*180 - 5*30 + 5 = 800 + 1125 - 150 + 5 = 1780
    assert metrics["bmr"] == 1780, f"Expected BMR 1780, got {metrics['bmr']}"
    
    # Expected TDEE: 1780 * 1.55 = 2759
    assert metrics["tdee"] == 2759, f"Expected TDEE 2759, got {metrics['tdee']}"
    
    # Expected Target Calories: TDEE - 500 = 2259. Recalculated using macros:
    # Protein: 80 * 2 = 160g (640 kcal)
    # Fat: 2259 * 0.25 = 564.75 kcal -> round to fat_g = 63g -> 63*9 = 567 kcal
    # Carbs: 2259 - 640 - 564.75 = 1054.25 kcal -> round to carb_g = 264g -> 264*4 = 1056 kcal
    # Final calories = 640 + 564.75 + 1054.25 = 2259
    assert metrics["protein_g"] == 160, f"Expected Protein 160g, got {metrics['protein_g']}"
    assert metrics["target_calories"] == 2259, f"Expected Target Calories 2259, got {metrics['target_calories']}"
    assert metrics["fat_g"] == 63, f"Expected Fat 63g, got {metrics['fat_g']}"
    assert metrics["carb_g"] == 264, f"Expected Carbs 264g, got {metrics['carb_g']}"
    
    # Hydration: 80 * 0.035 + 0.5 = 2.8 + 0.5 = 3.3 L
    assert metrics["water_liters"] == 3.3, f"Expected Water 3.3L, got {metrics['water_liters']}"
    print("test_male_fat_loss passed!")

def test_female_muscle_gain():
    profile = {
        "age": 25,
        "gender": "Female",
        "height_cm": 165,
        "weight_kg": 60,
        "activity_level": "Lightly Active",
        "goal_type": "Muscle Gain",
        "workout_experience": "Beginner"
    }
    
    metrics = calculate_metrics(profile)
    assert metrics is not None, "Metrics calculation failed for female profile"
    
    # Expected BMR: 10*60 + 6.25*165 - 5*25 - 161 = 600 + 1031.25 - 125 - 161 = 1345.25 -> 1345
    assert metrics["bmr"] == 1345, f"Expected BMR 1345, got {metrics['bmr']}"
    
    # Expected TDEE: 1345.25 * 1.375 = 1849.7 -> 1850
    assert metrics["tdee"] == 1850, f"Expected TDEE 1850, got {metrics['tdee']}"
    
    # Expected Calories: 1850 + 300 = 2150
    # Protein: 60 * 2 = 120g (480 kcal)
    # Fat: 2150 * 0.25 = 537.5 kcal -> round to fat_g = 60g -> 60*9 = 540 kcal
    # Carbs: 2150 - 480 - 537.5 = 1132.5 kcal -> round to carb_g = 283g -> 283*4 = 1132 kcal
    # Final calories = 480 + 537.5 + 1132.5 = 2150 kcal
    assert metrics["target_calories"] == 2150, f"Expected Target Calories 2150, got {metrics['target_calories']}"
    
    # Hydration: 60 * 0.035 = 2.1 L
    assert metrics["water_liters"] == 2.1, f"Expected Water 2.1L, got {metrics['water_liters']}"
    print("test_female_muscle_gain passed!")

if __name__ == "__main__":
    test_male_fat_loss()
    test_female_muscle_gain()
    print("All mathematical calculations verify successfully!")
