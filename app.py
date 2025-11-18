# --------------------------------------------------------------------------
# --- AI TRAVEL PLANNER (PROFESSIONAL UI VERSION - CORRECTED) ---
# --------------------------------------------------------------------------

import streamlit as st
import os
from langchain_openai import ChatOpenAI
from langchain_community.tools import DuckDuckGoSearchRun
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate

# --------------------------------------------------------------------------
# --- 1. ENTER YOUR OPENROUTER API KEY HERE ---
# --- This section is UNCHANGED ---
# --------------------------------------------------------------------------
OPENROUTER_API_KEY = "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"
# ⚠️ NOTE: Keep your key private. Don’t share or commit this code to GitHub.

# --------------------------------------------------------------------------
# --- 2. Function to Initialize OpenRouter LLM ---
# --- This section is UNCHANGED as requested ---
# --------------------------------------------------------------------------
def get_openrouter_llm():
    """
    Initializes and returns an OpenRouter LLM instance using the Mistral model.
    """
    api_key = OPENROUTER_API_KEY

    if not api_key or not api_key.startswith("sk-or-v1-"):
        st.error("❌ Invalid or missing OpenRouter API key in the code.")
        st.stop()

    try:
        return ChatOpenAI(
            model="mistralai/mistral-7b-instruct",
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=0.7,
            max_tokens=2048 # ### <<< OPTIMIZATION 1 >>> Increased token limit for more detailed plans.
        )
    except Exception as e:
        st.error(f"Error initializing model: {e}")
        st.stop()


# --------------------------------------------------------------------------
# --- 3. Define Agent Tools and Prompt ---
# --- This section is UNCHANGED as requested ---
# --------------------------------------------------------------------------
search_tool = DuckDuckGoSearchRun()
tools = [search_tool]

prompt_template = """
You are an expert travel agent. Your goal is to create a detailed, helpful, and exciting travel itinerary.
Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format to answer:

Question: the input question you must answer
Thought: You should always think about what to do to answer the user's request.
Action: The action to take, should be one of [{tool_names}]
Action Input: The input to the action (e.g., "tourist attractions in Paris")
Observation: The result of the action
... (this Thought/Action/Action Input/Observation can repeat multiple times)
Thought: I have gathered enough information to create a complete and final itinerary.
Final Answer: The final, well-structured travel plan presented clearly to the user.

Begin!

Question: {input}
Thought:{agent_scratchpad}
"""
prompt = PromptTemplate.from_template(prompt_template)


# --------------------------------------------------------------------------
# --- 4. Streamlit App UI ---
# --- This section is UNCHANGED ---
# --------------------------------------------------------------------------

st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ AI-Powered Travel Planner")
st.markdown("### Craft your perfect journey, right here, right now 🌍")
st.divider()

llm = get_openrouter_llm()
agent = create_react_agent(llm, tools, prompt)

# --- Initialize Agent Executor with the FIX ---
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=25  # ### <<< FIX 2 >>> Increased iteration limit to prevent timeouts on complex plans.
)

# --------------------------------------------------------------------------
# --- 5. User Input Section (in a clean sidebar) ---
# --- This section is UNCHANGED ---
# --------------------------------------------------------------------------

st.sidebar.header("Tell Us About Your Dream Trip ✨")

with st.sidebar.form("travel_form"):
    destination = st.text_input("📍 Where are you going?", placeholder="e.g., Paris, France")
    duration = st.number_input("⏳ How many days?", min_value=1, max_value=30, value=5)
    travelers = st.number_input("👥 How many people?", min_value=1, max_value=20, value=2)

    interests = st.multiselect(
        "🎨 What are your interests?",
        ["Sightseeing", "Adventure", "Relaxation", "Foodie", "Culture & History", "Nightlife", "Shopping"],
        default=["Sightseeing", "Foodie"]
    )

    budget = st.selectbox(
        "💰 What's your budget?",
        ["💵 Budget-Friendly", "💰💰 Mid-Range", "💎 Luxury"]
    )

    submitted = st.form_submit_button("🌎 Generate Itinerary")

# --------------------------------------------------------------------------
# --- 6. Itinerary Generation and Display ---
# --- This section is UNCHANGED ---
# --------------------------------------------------------------------------

if submitted:
    if not destination:
        st.error("Please enter a destination to begin planning.")
    else:
        interests_str = ", ".join(interests)
        user_input = (
            f"Plan a {duration}-day trip to {destination} for {travelers} people. "
            f"Their interests are: {interests_str}. "
            f"The trip should be on a {budget} budget."
        )

        with st.spinner("🧭 Our AI agent is crafting your perfect journey... Please wait..."):
            try:
                response = agent_executor.invoke({"input": user_input})
                st.subheader("🗺️ Your Personalized Itinerary:")
                st.markdown(response["output"])

            except Exception as e:
                st.error(f"❌ An error occurred while generating the itinerary: {e}")
                st.info("This might be due to an API key issue or a network problem with OpenRouter.")
else:
    st.info("Fill in your trip details on the left sidebar and click 'Generate Itinerary' to start!")
    st.image("https://images.unsplash.com/photo-1501785888041-af3ef285b470", caption="Let's plan your next adventure!")