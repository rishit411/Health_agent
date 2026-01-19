# =========================
# Asyncio bootstrap (MUST be first)
# =========================
import asyncio

try:
    asyncio.get_running_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

# =========================
# Imports
# =========================
import streamlit as st
from agno.agent import Agent
from agno.run.agent import RunOutput
from agno.models.google import Gemini

# =========================
# Page config
# =========================
st.set_page_config(
    page_title="AI Health & Fitness Planner",
    page_icon="🏋️‍♂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# Styling
# =========================
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0fff4;
        border: 1px solid #9ae6b4;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fffaf0;
        border: 1px solid #fbd38d;
    }
    div[data-testid="stExpander"] div[role="button"] p {
        font-size: 1.1rem;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# =========================
# UI helpers
# =========================
def display_dietary_plan(plan_content):
    with st.expander("📋 Your Personalized Dietary Plan", expanded=True):
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("### 🎯 Why this plan works")
            st.info(plan_content.get("why_this_plan_works", "Information not available"))
            st.markdown("### 🍽️ Meal Plan")
            st.write(plan_content.get("meal_plan", "Plan not available"))

        with col2:
            st.markdown("### ⚠️ Important Considerations")
            considerations = plan_content.get("important_considerations", "").split('\n')
            for consideration in considerations:
                if consideration.strip():
                    st.warning(consideration)


def display_fitness_plan(plan_content):
    with st.expander("💪 Your Personalized Fitness Plan", expanded=True):
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("### 🎯 Goals")
            st.success(plan_content.get("goals", "Goals not specified"))
            st.markdown("### 🏋️‍♂️ Exercise Routine")
            st.write(plan_content.get("routine", "Routine not available"))

        with col2:
            st.markdown("### 💡 Pro Tips")
            tips = plan_content.get("tips", "").split('\n')
            for tip in tips:
                if tip.strip():
                    st.info(tip)

# =========================
# Main app
# =========================
def main():
    if 'dietary_plan' not in st.session_state:
        st.session_state.dietary_plan = {}
        st.session_state.fitness_plan = {}
        st.session_state.qa_pairs = []
        st.session_state.plans_generated = False

    st.title("🏋️‍♂️ AI Health & Fitness Planner")
    st.markdown("""
        <div style='background-color: #00008B; padding: 1rem; border-radius: 0.5rem; margin-bottom: 2rem; color: white;'>
        Get personalized dietary and fitness plans tailored to your goals and preferences.
        Our AI-powered system considers your unique profile to create the perfect plan for you.
        </div>
    """, unsafe_allow_html=True)

    # =========================
    # Sidebar
    # =========================
    with st.sidebar:
        st.header("🔑 API Configuration")
        gemini_api_key = st.text_input(
            "Gemini API Key",
            type="password",
            help="Enter your Gemini API key to access the service"
        )

        if not gemini_api_key:
            st.warning("⚠️ Please enter your Gemini API Key to proceed")
            st.markdown("[Get your API key here](https://aistudio.google.com/apikey)")
            return

        st.success("API Key accepted!")

    # =========================
    # Model init
    # =========================
    try:
        gemini_model = Gemini(
            id="models/gemini-1.5-flash-latest",
            api_key=gemini_api_key
        )
    except Exception as e:
        st.error(f"❌ Error initializing Gemini model: {e}")
        return

    # =========================
    # User profile
    # =========================
    st.header("👤 Your Profile")

    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("Age", min_value=10, max_value=100, step=1)
        height = st.number_input("Height (cm)", min_value=100.0, max_value=250.0, step=0.1)
        activity_level = st.selectbox(
            "Activity Level",
            ["Sedentary", "Lightly Active", "Moderately Active", "Very Active", "Extremely Active"]
        )
        dietary_preferences = st.selectbox(
            "Dietary Preferences",
            ["Vegetarian", "Keto", "Gluten Free", "Low Carb", "Dairy Free"]
        )

    with col2:
        weight = st.number_input("Weight (kg)", min_value=20.0, max_value=300.0, step=0.1)
        sex = st.selectbox("Sex", ["Male", "Female", "Other"])
        fitness_goals = st.selectbox(
            "Fitness Goals",
            ["Lose Weight", "Gain Muscle", "Endurance", "Stay Fit", "Strength Training"]
        )

    # =========================
    # Generate plans
    # =========================
    if st.button("🎯 Generate My Personalized Plan", use_container_width=True):
        with st.spinner("Creating your perfect health and fitness routine..."):
            try:
                dietary_agent = Agent(
                    name="Dietary Expert",
                    role="Provides personalized dietary recommendations",
                    model=gemini_model,
                    instructions=[
                        "Consider the user's input, including dietary restrictions and preferences.",
                        "Suggest a detailed meal plan for breakfast, lunch, dinner, and snacks.",
                        "Explain why the plan supports the user's fitness goal.",
                        "Keep the output clear and structured."
                    ]
                )

                fitness_agent = Agent(
                    name="Fitness Expert",
                    role="Provides personalized fitness recommendations",
                    model=gemini_model,
                    instructions=[
                        "Provide a structured workout routine.",
                        "Include warm-up, workout, and cool-down.",
                        "Explain benefits briefly.",
                        "Ensure exercises are practical."
                    ]
                )

                user_profile = f"""
                Age: {age}
                Weight: {weight} kg
                Height: {height} cm
                Sex: {sex}
                Activity Level: {activity_level}
                Dietary Preferences: {dietary_preferences}
                Fitness Goals: {fitness_goals}
                """

                dietary_response: RunOutput = dietary_agent.run(user_profile)
                fitness_response: RunOutput = fitness_agent.run(user_profile)

                st.session_state.dietary_plan = {
                    "why_this_plan_works": "Balanced macros aligned with your fitness goal",
                    "meal_plan": dietary_response.content,
                    "important_considerations": """
                    - Stay hydrated
                    - Adjust portions if needed
                    - Prioritize whole foods
                    - Listen to your body
                    """
                }

                st.session_state.fitness_plan = {
                    "goals": "Improve strength, endurance, and overall fitness",
                    "routine": fitness_response.content,
                    "tips": """
                    - Maintain good form
                    - Rest adequately
                    - Track progress
                    - Stay consistent
                    """
                }

                st.session_state.plans_generated = True
                st.session_state.qa_pairs = []

                display_dietary_plan(st.session_state.dietary_plan)
                display_fitness_plan(st.session_state.fitness_plan)

            except Exception as e:
                st.error(f"❌ An error occurred: {e}")

    # =========================
    # Q&A
    # =========================
    if st.session_state.plans_generated:
        st.header("❓ Questions about your plan?")
        question = st.text_input("Ask anything about your diet or workout")

        if st.button("Get Answer"):
            if question:
                with st.spinner("Thinking..."):
                    try:
                        context = f"""
                        Dietary Plan:
                        {st.session_state.dietary_plan.get('meal_plan', '')}

                        Fitness Plan:
                        {st.session_state.fitness_plan.get('routine', '')}

                        User Question:
                        {question}
                        """

                        qa_agent = Agent(
                            model=gemini_model,
                            debug_mode=True,
                            markdown=True
                        )

                        response: RunOutput = qa_agent.run(context)
                        st.session_state.qa_pairs.append((question, response.content))

                    except Exception as e:
                        st.error(f"❌ Error answering question: {e}")

        if st.session_state.qa_pairs:
            st.header("💬 Q&A History")
            for q, a in st.session_state.qa_pairs:
                st.markdown(f"**Q:** {q}")
                st.markdown(f"**A:** {a}")

# =========================
# Entry point
# =========================
if __name__ == "__main__":
    main()
