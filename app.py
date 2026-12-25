
import os
import requests
import streamlit as st
import base64
import re
from dotenv import load_dotenv

load_dotenv()

API_KEY = API_KEY = os.getenv("GROQ_API_KEY") or st.secrets.get("GROQ_API_KEY")
API_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "qwen/qwen3.8-27b"
def get_food_image(dish_name):
    try:
        url = "https://commons.wikimedia.org/w/api.php"

        headers = {
            "User-Agent": "WorldChefAI/1.0"
        }

        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": f"{dish_name} food dish",
            "srnamespace": 6,
            "srlimit": 10,
            "format": "json"
        }

        response = requests.get(
            url,
            params=search_params,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        results = response.json().get(
            "query", {}
        ).get("search", [])

        if not results:
            return None

        for item in results:
            image_params = {
                "action": "query",
                "titles": item["title"],
                "prop": "imageinfo",
                "iiprop": "url",
                "iiurlwidth": 1200,
                "format": "json"
            }

            image_response = requests.get(
                url,
                params=image_params,
                headers=headers,
                timeout=20
            )

            image_response.raise_for_status()

            pages = image_response.json().get(
                "query", {}
            ).get("pages", {})

            for page in pages.values():
                image_info = page.get("imageinfo", [])

                if image_info:
                    image_url = (
                        image_info[0].get("thumburl")
                        or image_info[0].get("url")
                    )

                    if image_url:
                        return image_url

    except requests.exceptions.RequestException as error:
        st.error(f"Image search error: {error}")

    return None

st.set_page_config(
    page_title="WorldChef AI",
    page_icon="🍳",
    layout="wide"
)
# GOOGLE LOGIN SYSTEM

if not st.user.is_logged_in:
    st.title("🍳 Welcome to WorldChef AI")
    st.write("Sign in to access your personal cooking assistant.")

    st.button(
        "Continue with Google",
        on_click=st.login
    )

    st.stop()

# LOGGED-IN USER

st.sidebar.success(f"Welcome, {st.user.name}!")

st.sidebar.button(
    "Log Out",
    on_click=st.logout
)

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(135deg, #101010, #1B1916, #242019);
    color: #F5F0E6;
}

/* Main title */
.main-title {
    font-family: Georgia, serif;
    font-size: 54px;
    font-weight: 800;
    color: #D8B56D;
    text-align: center;
    letter-spacing: 2px;
    margin-top: 25px;
    margin-bottom: 12px;
}

/* Subtitle */
.subtitle {
    color: #C8BDA9;
    text-align: center;
    font-size: 18px;
    letter-spacing: 1px;
}

/* Section headings */
h1, h2, h3 {
    color: #D8B56D !important;
    font-family: Georgia, serif;
}

/* Form styling */
div[data-testid="stForm"] {
    background-color: #201E1A;
    border: 1px solid #8B7043;
    border-radius: 18px;
    padding: 28px;
}

/* Buttons */
div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(135deg, #D8B56D, #B58A45);
    color: #17140F;
    font-weight: 700;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    transition: 0.3s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: #F0D49A;
    color: #101010;
    border: 1px solid #F0D49A;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background-color: #302D27;
    color: #F5F0E6;
    border-radius: 8px;
}

/* Labels */
label, .stMarkdown p {
    color: #E4DCCB;
}

/* Divider */
hr {
    border-color: #6F5937;
}

</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-title">🍳 WorldChef AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Discover. Cook. Explore. Your personal AI chef.</div>',
    unsafe_allow_html=True
)

st.write("")
st.markdown("### 👨‍🍳 What would you like to do today?")

mode = st.radio(
    "Choose your cooking mode",
    [
        "Cook a specific dish",
        "Discover recipes from ingredients"
    ],
    horizontal=True
)

with st.form("recipe_form"):

    dish = ""

    if mode == "Cook a specific dish":

        dish = st.text_input(
            "What dish would you like to cook?",
            placeholder="e.g. Chicken Biryani, Japanese Ramen..."
        )

    else:

        ingredients = st.text_area(
            "Enter the ingredients available in your kitchen",
            placeholder="e.g. Chicken, rice, eggs, onion, tomato, garlic..."
        )

        cuisine_preference = st.selectbox(
            "Preferred cuisine",
            [
                "Any Cuisine",
                "Indian",
                "Italian",
                "Japanese",
                "Chinese",
                "Korean",
                "Mexican",
                "French",
                "Thai",
                "Other"
            ]
        )

    cuisine = st.selectbox(
        "Choose cuisine",
        [
            "Any Cuisine",
            "Indian",
            "Italian",
            "Japanese",
            "Chinese",
            "Korean",
            "Mexican",
            "French",
            "Thai",
            "Spanish",
            "Other"
        ],
        key="main_cuisine"
    )

    diet = st.selectbox(
        "Dietary preference",
        [
            "No restriction",
            "Vegetarian",
            "Vegan",
            "Non-vegetarian",
            "High-protein",
            "Gluten-free"
        ]
    )

    servings = st.number_input(
        "Number of servings",
        min_value=1,
        max_value=20,
        value=2
    )

    allergies = st.text_input(
        "Allergies or ingredients to avoid",
         placeholder="e.g. Peanuts, dairy, shellfish..."
    )
    uploaded_image = st.file_uploader(
        "📸 Upload a photo of your kitchen ingredients",
        type=["jpg", "jpeg", "png", "webp"],
        help="Upload a clear photograph of the ingredients you have."
)
    generate = st.form_submit_button(
    "🍽️ Generate My Recipe",
    use_container_width=True
)

if generate:

    if mode == "Cook a specific dish":
        if not dish.strip():
            st.warning("Please enter a dish name.")
            st.stop()

        user_request = f"Prepare a recipe for: {dish}"

    else:
        if not ingredients.strip():
            st.warning("Please enter at least one ingredient.")
            st.stop()

        user_request = f"""
Find suitable dishes that can be made using these ingredients:
{ingredients}

Preferred cuisine: {cuisine_preference}

Suggest 5 different dishes from suitable cuisines.
Explain briefly why the ingredients work for each dish.
Then select the best matching dish and provide its complete recipe.
"""

    if not API_KEY:
        st.error("Groq API key not found. Check your .env file.")
        st.stop()

    prompt = f"""
You are WorldChef AI, an expert international chef.

User request:
{user_request}

Cuisine: {cuisine}
Dietary preference: {diet}
Servings: {servings}
Allergies and ingredients to avoid: {allergies or "Not specified"}

Instructions:

1. Respect the dietary preference and allergies.
2. For ingredient discovery, suggest five suitable dishes.
3. Explain the best dish selection.
4. Give the dish's regional origin where reliably known.
5. List all ingredients with quantities.
6. Give preparation and cooking times.
7. Explain every cooking step clearly.
8. Provide cooking temperatures where relevant.
9. Suggest substitutions for unavailable ingredients.
10. Give serving and storage instructions.
11. At the very beginning of your response, provide estimated
    nutrition per serving in exactly this format:
    Calories: [number] kcal
    Protein: [number] g
    Carbohydrates: [number] g
    Fat: [number] g

12. Keep the entire recipe concise and beginner-friendly.
    Include all essential ingredients and cooking steps.
    Ensure the recipe is complete and not cut off.
    Label all nutritional values as estimates.

Never suggest an ingredient that conflicts with a
declared allergy or dietary restriction.

Do not pretend that a dish is traditionally authentic
if you are providing an adaptation.

Make the recipe beginner-friendly and practical.
Mark nutritional values as estimates.
"""

    with st.spinner("👨‍🍳 Your personal AI chef is thinking..."):

        try:
            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            }

                
            user_content = [
                {
                    "type": "text",
                    "text": prompt + """

                    Also examine the uploaded kitchen photograph.
                    Identify all visible ingredients.
                    Use the identified ingredients to suggest
                    suitable recipes. Do not assume ingredients
                    that are not clearly visible.
                    """
                }
            ]

            if uploaded_image is not None:
                image_bytes = uploaded_image.getvalue()
                image_base64 = base64.b64encode(image_bytes).decode("utf-8")
                image_mime = uploaded_image.type or "image/jpeg"

                user_content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{image_mime};base64,{image_base64}"
                    }
                })

            payload = {
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are WorldChef AI, a knowledgeable "
                            "international chef and cooking assistant. "
                            "Be accurate, creative and food-safe."
                        )
                    },
                    {
                        "role": "user",
                        "content": user_content
                    }
                ],
                "temperature": 0.6,
                "max_completion_tokens": 1000
            }

            response = requests.post(
                API_URL,
                headers=headers,
                json=payload,
                timeout=120
            )

            if response.status_code == 200:

                data = response.json()
                recipe = data["choices"][0]["message"]["content"]
                nutrition = {}

                nutrition_patterns = {
                    "Calories": r"Calories:\s*([\d,]+(?:\.\d+)?)\s*kcal",
                    "Protein": r"Protein:\s*([\d,]+(?:\.\d+)?)\s*g",
                    "Carbohydrates": r"Carbohydrates:\s*([\d,]+(?:\.\d+)?)\s*g",
                    "Fat": r"Fat:\s*([\d,]+(?:\.\d+)?)\s*g",
                }

                for nutrient, pattern in nutrition_patterns.items():
                    match = re.search(pattern, recipe, re.IGNORECASE)
                    if match:
                        nutrition[nutrient] = match.group(1)

                st.success("Your WorldChef recipe is ready!")
                st.divider()

                st.markdown("## 🍽️ Your WorldChef Results")

                search_dish = (
                    dish if mode == "Cook a specific dish"
                    else ingredients
                )

                image_url = get_food_image(search_dish)

                if image_url:
                    st.image(
                        image_url,
                        caption=f"Discover: {search_dish}",
                        use_container_width=True
                    )
                else:
                    st.warning("No matching food image found. Please try again later.")

                if len(nutrition) == 4:
                    st.markdown("### 🥗 Nutrition Breakdown (per serving)")
                    col1, col2, col3, col4 = st.columns(4)

                    with col1:
                        st.metric("Calories", f"{nutrition['Calories']} kcal")

                    with col2:
                        st.metric("Protein", f"{nutrition['Protein']} g")

                    with col3:
                        st.metric("Carbohydrates", f"{nutrition['Carbohydrates']} g")

                    with col4:
                        st.metric("Fat", f"{nutrition['Fat']} g")
                else:
                    st.info("Nutrition estimates are included in the recipe below.")

                st.markdown(recipe)
                st.download_button(
                    "📥 Download Your Recipe",
                    data=recipe,
                    file_name="WorldChef_Recipe.md",
                    mime="text/markdown"
                )

            elif response.status_code == 401:
                st.error("API authentication failed. Check your API key.")

            elif response.status_code == 429:
                st.error("Groq API rate limit reached.")
                st.code(response.text[:2000])

            else:
                st.error(
                    f"Groq API error: {response.status_code}"
                )
                st.code(response.text[:1000])

        except requests.exceptions.Timeout:
            st.error("The request timed out. Please try again.")

        except requests.exceptions.RequestException as error:
            st.error(f"Connection error: {error}")

        except (KeyError, IndexError, TypeError):
            st.error("Unexpected response from the AI.")

st.divider()

st.markdown(
    "<center>🌍 WorldChef AI | Your kitchen, without borders.</center>",
    unsafe_allow_html=True
)
