import os

from dotenv import load_dotenv
from groq import Groq


# ==========================================
# Load .env
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

load_dotenv(
    os.path.join(BASE_DIR, ".env")
)


# ==========================================
# Get Groq API Key
# ==========================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found in backend/.env"
    )


# ==========================================
# Create Groq Client
# ==========================================

client = Groq(
    api_key=GROQ_API_KEY
)


# ==========================================
# Generate Personalized Diet
# ==========================================

def generate_diet(
    age,
    weight,
    height,
    goal,
    diet_type,
    obesity,
    hypertension,
    diabetes,
    heart_disease
):

    prompt = f"""
You are NutriGuardian AI, a nutrition and healthy
meal-planning assistant.

Create a healthy one-day personalized meal plan.

USER INFORMATION:

Age: {age}
Weight: {weight} kg
Height: {height} cm
Goal: {goal}
Diet Type: {diet_type}

HEALTH CONDITIONS:

Obesity: {obesity}
Hypertension: {hypertension}
Diabetes: {diabetes}
Heart Disease: {heart_disease}


IMPORTANT INSTRUCTIONS:

1. Create a practical and balanced one-day meal plan.

2. Respect the user's selected diet type.

3. Consider the user's selected goal.

4. If Obesity is "Yes":
   - Prefer balanced, nutrient-dense foods.
   - Avoid excessive calories.
   - Avoid excessive sugar.
   - Avoid highly processed foods.
   - Do not recommend extreme dieting.

5. If Hypertension is "Yes":
   - Prefer lower-sodium foods.
   - Avoid excessive salt.
   - Avoid highly processed foods.
   - Include vegetables and fruits.
   - Prefer heart-healthy food choices.

6. If Diabetes is "Yes":
   - Prefer balanced carbohydrate portions.
   - Avoid excessive added sugar.
   - Prefer high-fiber foods.
   - Avoid sugary drinks.
   - Do not recommend extreme carbohydrate restriction.

7. If Heart Disease is "Yes":
   - Prefer vegetables, fruits, whole grains,
     legumes and lean protein.
   - Prefer healthy unsaturated fats.
   - Limit excessive saturated fat and sodium.
   - Avoid highly processed foods.

8. If multiple conditions are "Yes":
   - Consider all selected conditions together.
   - Create a balanced and practical meal plan.
   - Avoid extreme restrictions.

9. Do not recommend unsafe or extreme weight loss.

10. Do not claim to diagnose or cure any disease.

11. Give practical and easy-to-follow food suggestions.

12. Mention that medical conditions should be managed
    with guidance from a qualified healthcare professional.

Return exactly in this format:

Breakfast:
Lunch:
Dinner:
Snacks:
Calories:
Health Tips:
"""


    try:

        response = client.chat.completions.create(

            # Use an available Groq model
            model="openai/gpt-oss-20b",

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are NutriGuardian AI, "
                        "a careful nutrition and healthy "
                        "meal-planning assistant."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.7,

            max_tokens=1000
        )


        result = response.choices[0].message.content

        if not result:
            raise Exception(
                "Groq returned an empty response."
            )

        return result


    except Exception as e:

        print(
            "Diet Planner Groq Error:",
            str(e)
        )

        raise Exception(
            f"Unable to generate meal plan: {str(e)}"
        )