import streamlit as st
import time
from utils import calculate_metrics, call_ollama, extract_profile_data
from prompts import NUTRITION_SYSTEM_PROMPT, WORKOUT_SYSTEM_PROMPT, RECOVERY_SYSTEM_PROMPT, PROGRESS_SYSTEM_PROMPT

# Set page configuration
st.set_page_config(
    page_title="FITCOACH AI - Professional Transformation Assistant",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Design Aesthetics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Main container background */
    .stApp {
        background: linear-gradient(135deg, #0e1117 0%, #161a24 100%);
        color: #f0f2f6;
    }
    
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #11151e !important;
        border-right: 1px solid #1f2937;
    }
    
    /* Custom Card Style */
    .premium-card {
        background: rgba(22, 28, 41, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(10px);
    }
    
    /* Header gradients */
    .gradient-text {
        background: linear-gradient(90deg, #ff4b4b 0%, #ff8533 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }
    
    .gradient-tracker {
        background: linear-gradient(90deg, #00f2fe 0%, #4facfe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }
    
    /* Metric boxes */
    .metric-container {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 10px;
    }
    
    .metric-box {
        flex: 1;
        min-width: 140px;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        border: 1px solid rgba(255,255,255,0.05);
        transition: transform 0.2s;
    }
    .metric-box:hover {
        transform: translateY(-2px);
    }
    
    .cal-box { background: rgba(255, 75, 75, 0.15); border-left: 4px solid #ff4b4b; }
    .pro-box { background: rgba(255, 133, 51, 0.15); border-left: 4px solid #ff8533; }
    .carb-box { background: rgba(254, 215, 0, 0.15); border-left: 4px solid #fed700; }
    .fat-box { background: rgba(0, 242, 254, 0.15); border-left: 4px solid #00f2fe; }
    .water-box { background: rgba(79, 172, 254, 0.15); border-left: 4px solid #4facfe; }

    .metric-label { font-size: 0.85rem; color: #8a99ad; text-transform: uppercase; letter-spacing: 0.5px; }
    .metric-value { font-size: 1.6rem; font-weight: 700; margin-top: 5px; }
    
    /* Custom subheaders */
    h2, h3 {
        color: #ffffff;
    }
    
    /* Info Checklist items */
    .checklist-item {
        display: flex;
        align-items: center;
        margin-bottom: 8px;
        font-size: 0.9rem;
    }
    
    .checklist-icon {
        margin-right: 8px;
    }
    
    /* Buttons styling */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
</style>
""", unsafe_allow_html=True)

# Define Required Profile Keys
PROFILE_KEYS = {
    "name": "Name",
    "age": "Age (years)",
    "gender": "Gender",
    "height_cm": "Height (cm)",
    "weight_kg": "Current Weight (kg)",
    "goal_type": "Goal Type",
    "goal_weight_kg": "Goal Weight (kg)",
    "duration_weeks": "Duration (weeks)",
    "activity_level": "Activity Level",
    "diet_preference": "Diet Preference",
    "allergies": "Allergies",
    "medical_conditions": "Medical Conditions",
    "injuries": "Injuries",
    "workout_experience": "Workout Experience",
    "workout_days": "Workout Days/Week",
    "workout_time_mins": "Workout Time/Day (mins)",
    "equipment": "Equipment Available",
    "sleep_hours": "Average Sleep (hours)"
}

# Initialize Session State Variables
if "profile" not in st.session_state:
    st.session_state.profile = {k: None for k in PROFILE_KEYS.keys()}

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I am **FITCOACH AI**, your professional fitness transformation assistant. My mission is to help you achieve your body transformation goals through a personalized nutrition, training, and recovery program.\n\nTo build your custom plan, I need to understand your body, lifestyle, and goals. Let's do a quick assessment.\n\nTo start, could you please tell me **your name, age, and gender**?"
        }
    ]

if "report" not in st.session_state:
    st.session_state.report = None

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "💬 Coach Chat"

# Sidebar Content
with st.sidebar:
    st.markdown("<h2 style='margin-bottom:0;'>🏋️ FITCOACH AI</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color:#8a99ad; font-size:0.9rem; margin-top:0;'>Powered by Ollama</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Ollama Connection Settings
    st.markdown("### ⚙️ Connection Settings")
    model_name = st.text_input("Ollama Model Name", value="llama3", help="Type the name of the model you have pulled in Ollama (e.g., llama3, mistral, gemma)")
    host_url = st.text_input("Ollama Host URL", value="http://localhost:11434", help="Specify local host URL where Ollama is running")
    
    st.markdown("---")
    
    # Progress Calculation
    completed_fields = sum(1 for k in PROFILE_KEYS.keys() if st.session_state.profile.get(k) is not None)
    total_fields = len(PROFILE_KEYS)
    completion_percentage = int((completed_fields / total_fields) * 100)
    
    st.markdown(f"### 📊 Profile Completion: <span class='gradient-tracker'>{completion_percentage}%</span>", unsafe_allow_html=True)
    st.progress(completed_fields / total_fields)
    
    # Profile Checklist details
    st.markdown("#### Collected Details")
    for key, label in PROFILE_KEYS.items():
        val = st.session_state.profile.get(key)
        if val is not None:
            st.markdown(f"<div class='checklist-item'><span class='checklist-icon'>🟢</span><b>{label}:</b> {val}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='checklist-item' style='color:#8a99ad;'><span class='checklist-icon'>⚪</span>{label}</div>", unsafe_allow_html=True)
            
    st.markdown("---")
    
    # Action buttons
    col_demo, col_reset = st.columns(2)
    with col_demo:
        if st.button("Load Demo Profile", help="Fills in a sample profile to test immediately"):
            demo_data = {
                "name": "Jane Doe",
                "age": 28,
                "gender": "Female",
                "height_cm": 165,
                "weight_kg": 68,
                "goal_type": "Fat Loss",
                "goal_weight_kg": 58,
                "duration_weeks": 12,
                "activity_level": "Moderately Active",
                "diet_preference": "Vegetarian",
                "allergies": "None",
                "medical_conditions": "None",
                "injuries": "Mild lower back stiffness",
                "workout_experience": "Intermediate",
                "workout_days": 4,
                "workout_time_mins": 60,
                "equipment": "Gym Access",
                "sleep_hours": 7
            }
            st.session_state.profile = demo_data
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Demo profile loaded! Your details are checked off. I have calculated your body composition metrics and you are now ready to generate your **Personalized Fitness Transformation Report**."
            })
            st.rerun()
            
    with col_reset:
        if st.button("Reset Chat", type="secondary", help="Clears all messages and resets profile data"):
            st.session_state.profile = {k: None for k in PROFILE_KEYS.keys()}
            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": "Let's reset and start fresh! I am ready for a new assessment.\n\nCould you please tell me **your name, age, and gender** to begin?"
                }
            ]
            st.session_state.report = None
            st.rerun()

# Calculate health metrics if profile parameters are present
metrics = calculate_metrics(st.session_state.profile)

# Main Screen Layout
st.markdown("<h1>FITCOACH AI <span class='gradient-text'>Transformation Hub</span></h1>", unsafe_allow_html=True)

# Display Metrics Bar if calculated
if metrics:
    st.markdown("### 🧬 Body Analysis & Macro Composition Targets", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-box cal-box">
            <div class="metric-label">Target Calories</div>
            <div class="metric-value">{int(metrics['target_calories'])} kcal</div>
            <div style="font-size:0.75rem; color:#ffb3b3; margin-top:2px;">BMR: {int(metrics['bmr'])} kcal</div>
        </div>
        <div class="metric-box pro-box">
            <div class="metric-label">Protein Target</div>
            <div class="metric-value">{int(metrics['protein_g'])}g</div>
            <div style="font-size:0.75rem; color:#ffccb3; margin-top:2px;">{int(metrics['protein_kcal'])} kcal (2.0g/kg)</div>
        </div>
        <div class="metric-box carb-box">
            <div class="metric-label">Carbs Target</div>
            <div class="metric-value">{int(metrics['carb_g'])}g</div>
            <div style="font-size:0.75rem; color:#fff5cc; margin-top:2px;">{int(metrics['carb_kcal'])} kcal</div>
        </div>
        <div class="metric-box fat-box">
            <div class="metric-label">Fats Target</div>
            <div class="metric-value">{int(metrics['fat_g'])}g</div>
            <div style="font-size:0.75rem; color:#ccf9ff; margin-top:2px;">{int(metrics['fat_kcal'])} kcal (25%)</div>
        </div>
        <div class="metric-box water-box">
            <div class="metric-label">Hydration Target</div>
            <div class="metric-value">{metrics['water_liters']} L</div>
            <div style="font-size:0.75rem; color:#cce6ff; margin-top:2px;">Daily Water Intake</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(" ")

# Set Tabs
tab_chat, tab_report = st.tabs(["💬 Coach Chat", "📋 Transformation Report"])

# TAB 1: COACH CHAT
with tab_chat:
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Chat Input
    if user_input := st.chat_input("Enter your details here... (e.g. 'I weigh 70kg and my height is 178cm')"):
        # Display user message
        with st.chat_message("user"):
            st.write(user_input)
        
        # Add to history
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Generate Assistant response
        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            
            with st.spinner("Analyzing response..."):
                try:
                    # Call utility to extract variables and get next question
                    extracted, reply_text = extract_profile_data(
                        user_message=user_input,
                        chat_history=st.session_state.messages[:-1],
                        current_profile=st.session_state.profile,
                        model=model_name,
                        host=host_url
                    )
                    
                    # Update profile fields in session state
                    for key, val in extracted.items():
                        if key in st.session_state.profile:
                            # Parse numeric variables
                            if key in ["age", "workout_days"]:
                                try: st.session_state.profile[key] = int(val)
                                except Exception: st.session_state.profile[key] = val
                            elif key in ["height_cm", "weight_kg", "goal_weight_kg", "duration_weeks", "workout_time_mins", "sleep_hours"]:
                                try: st.session_state.profile[key] = float(val)
                                except Exception: st.session_state.profile[key] = val
                            else:
                                st.session_state.profile[key] = val
                                
                    response_placeholder.markdown(reply_text)
                    st.session_state.messages.append({"role": "assistant", "content": reply_text})
                    st.rerun()
                    
                except ConnectionError as ce:
                    error_msg = f"⚠️ **Connection Error:** {str(ce)}\n\nPlease ensure Ollama is running locally and model `{model_name}` is pulled (`ollama pull {model_name}`)."
                    response_placeholder.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})
                except Exception as e:
                    error_msg = f"⚠️ An unexpected error occurred: {str(e)}"
                    response_placeholder.markdown(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

    # Call-to-action button if assessment is completed
    is_profile_complete = all(v is not None for v in st.session_state.profile.values())
    if is_profile_complete and st.session_state.report is None:
        st.markdown("<br>", unsafe_allow_html=True)
        st.info("🎉 **All profile details successfully collected!** You are now ready to generate your customized transformation report.")
        if st.button("🚀 Generate Transformation Report", type="primary", use_container_width=True):
            # Run multi-agent generation sequence
            st.session_state.report = "Generating..."
            st.rerun()

# TAB 2: TRANSFORMATION REPORT
with tab_report:
    # If the user has clicked "Generate Transformation Report"
    if st.session_state.report == "Generating...":
        st.markdown("### ⚙️ FITCOACH AI Expert Agents Assembling Plan...")
        
        # Silently runs agent operations with beautiful spinners
        steps = [
            ("🍎 Nutrition Expert Agent", NUTRITION_SYSTEM_PROMPT, "Designing calorie-controlled, nutrient-dense diet plan...", "diet"),
            ("🏋️ Workout Coach Agent", WORKOUT_SYSTEM_PROMPT, "Structuring training split and calculating progression schemes...", "workout"),
            ("🛌 Recovery Expert Agent", RECOVERY_SYSTEM_PROMPT, "Optimizing sleep hygiene and creating injury-prevention stretches...", "recovery"),
            ("📈 Progress Analyst", PROGRESS_SYSTEM_PROMPT, "Setting up weekly measurement protocols and daily checklists...", "progress")
        ]
        
        # Build prompt variables
        profile_summary = "\n".join([f"- {PROFILE_KEYS[k]}: {v}" for k, v in st.session_state.profile.items()])
        
        generated_sections = {}
        error_occurred = False
        
        for agent_name, sys_prompt, spinner_text, section_key in steps:
            status_container = st.empty()
            with status_container.container():
                with st.spinner(f"**[{agent_name}]** {spinner_text}"):
                    try:
                        # Format the system prompt with user profile and calculated metrics
                        formatted_sys_prompt = sys_prompt.format(
                            profile_summary=profile_summary,
                            target_calories=metrics["target_calories"],
                            protein_g=metrics["protein_g"],
                            protein_kcal=metrics["protein_kcal"],
                            fat_g=metrics["fat_g"],
                            fat_kcal=metrics["fat_kcal"],
                            carb_g=metrics["carb_g"],
                            carb_kcal=metrics["carb_kcal"],
                            water_liters=metrics["water_liters"],
                            diet_preference=st.session_state.profile["diet_preference"],
                            allergies=st.session_state.profile["allergies"],
                            goal_type=st.session_state.profile["goal_type"],
                            workout_experience=st.session_state.profile["workout_experience"],
                            workout_days=st.session_state.profile["workout_days"],
                            workout_time_mins=st.session_state.profile["workout_time_mins"],
                            equipment=st.session_state.profile["equipment"],
                            injuries=st.session_state.profile["injuries"],
                            sleep_hours=st.session_state.profile["sleep_hours"],
                            duration_weeks=st.session_state.profile["duration_weeks"]
                        )
                        
                        agent_response = call_ollama(
                            prompt="Generate the plan for this user based on your guidelines.",
                            system_prompt=formatted_sys_prompt,
                            model=model_name,
                            host=host_url
                        )
                        generated_sections[section_key] = agent_response
                        st.success(f"✔️ **{agent_name}** complete!")
                    except Exception as e:
                        st.error(f"❌ Error during {agent_name} execution: {str(e)}")
                        error_occurred = True
                        break
            time.sleep(0.5)
            
        if not error_occurred:
            # Build the Final Report in the specified format
            final_report = f"""# FITNESS TRANSFORMATION REPORT

## User Profile
{profile_summary}

## Body Analysis
- **Calculated BMI**: {metrics['bmi']} ({'Underweight' if metrics['bmi'] < 18.5 else 'Normal' if metrics['bmi'] < 25 else 'Overweight' if metrics['bmi'] < 30 else 'Obese'})
- **Estimated Maintenance Calories (TDEE)**: {int(metrics['tdee'])} kcal
- **Daily Target Calories**: {int(metrics['target_calories'])} kcal
- **Protein Requirement**: {int(metrics['protein_g'])}g ({int(metrics['protein_kcal'])} kcal)
- **Fat Requirement**: {int(metrics['fat_g'])}g ({int(metrics['fat_kcal'])} kcal)
- **Carbohydrate Requirement**: {int(metrics['carb_g'])}g ({int(metrics['carb_kcal'])} kcal)
- **Hydration Target**: {metrics['water_liters']} Liters/Day

*Calculations based on Mifflin-St Jeor formula (BMR) and adjusted for {st.session_state.profile['activity_level']} activity level and {st.session_state.profile['goal_type']} goals.*

## Personalized Diet Plan
{generated_sections['diet']}

## Personalized Workout Program
{generated_sections['workout']}

## Recovery Plan
{generated_sections['recovery']}

## Weekly Progress Tracking
{generated_sections['progress']}
"""
            st.session_state.report = final_report
            st.rerun()
        else:
            st.session_state.report = None
            st.error("Plan generation aborted due to an error. Please verify your connection settings and try again.")
            
    elif st.session_state.report is not None:
        # Show completed report!
        st.markdown(st.session_state.report)
        
        # Download button for Report
        st.markdown("<br>", unsafe_allow_html=True)
        st.download_button(
            label="📥 Download Transformation Report (Markdown)",
            data=st.session_state.report,
            file_name=f"FITCOACH_Report_{st.session_state.profile['name'].replace(' ', '_')}.md",
            mime="text/markdown",
            use_container_width=True
        )
    else:
        # Prompt completion first
        st.warning("⚠️ **Transformation Report is not ready yet.** Please complete the conversational assessment in the 'Coach Chat' tab first.")
        if metrics:
            st.info("💡 Your details are completely filled! Head over to the 'Coach Chat' tab and click the **Generate Transformation Report** button.")
