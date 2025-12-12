import streamlit as st
import PyPDF2
from io import BytesIO
import json
import os
import time

# --- 1. IMPORT AGENTS ---
from agents.summary_agent import SummaryAgent
from agents.chat_agent import ChatAgent
from agents.roadmap_agent import RoadmapAgent

# --- 2. CONFIG & THEME SETUP ---
st.set_page_config(page_title="AI Study Assistant", page_icon="🎓", layout="wide")

# Initialize Dark Mode State (Default: Dark)
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True 

# Define Theme Colors based on state
theme = {
    "bg": "#0e1117" if st.session_state.dark_mode else "#ffffff",
    "sidebar": "#262730" if st.session_state.dark_mode else "#f0f2f6",
    "text": "#ffffff" if st.session_state.dark_mode else "#000000",
    "card_border": "#30333d" if st.session_state.dark_mode else "#dcdcdc",
    "card_bg": "transparent"
}

# Apply Custom CSS
st.markdown(f"""
<style>
    /* Main Background */
    .stApp {{
        background-color: {theme['bg']};
        color: {theme['text']};
    }}
    /* Sidebar Background */
    [data-testid="stSidebar"] {{
        background-color: {theme['sidebar']};
    }}
    /* Hide Streamlit default menu/footer for cleaner look */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    
    /* Card-like containers for Home page */
    .css-1r6slb0 {{
        border-radius: 10px;
        border: 1px solid {theme['card_border']};
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }}
</style>
""", unsafe_allow_html=True)

# --- 3. UTILITY FUNCTIONS ---
PROGRESS_FILE = "progress.json"

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_progress(data):
    try:
        with open(PROGRESS_FILE, "w") as f:
            json.dump(data, f)
    except:
        pass

def extract_text_from_file(uploaded_file):
    try:
        reader = PyPDF2.PdfReader(BytesIO(uploaded_file.read()))
        text = ""
        for page in reader.pages:
            extract = page.extract_text()
            if extract: text += extract + "\n"
        return text
    except Exception as e:
        return f"ERROR: {str(e)}"

# --- 4. STATE INITIALIZATION ---
# Initialize Agents
if "chat_agent" not in st.session_state:
    st.session_state.chat_agent = ChatAgent(model="phi3:3.8b")
if "summary_agent" not in st.session_state:
    st.session_state.summary_agent = SummaryAgent(model="phi3:3.8b")
if "roadmap_agent" not in st.session_state:
    st.session_state.roadmap_agent = RoadmapAgent(model="phi3:3.8b")

# Initialize Data Memory
if "latest_material_text" not in st.session_state:
    st.session_state.latest_material_text = ""
if "progress" not in st.session_state:
    st.session_state.progress = load_progress()
if "last_filename" not in st.session_state:
    st.session_state.last_filename = ""

# --- 5. PROFESSIONAL SIDEBAR ---
with st.sidebar:
    st.image("https://img.icons8.com/clouds/200/book.png", width=100)
    st.title("Study Assistant")
    
    # Dark Mode Toggle
    st.session_state.dark_mode = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    if st.session_state.dark_mode:
        st.caption("Mode: Dark")
    else:
        st.caption("Mode: Light")

    st.markdown("---")
    
    # Navigation
    menu = st.radio(
        "Navigate", 
        ["🏠 Dashboard", "📄 Documents", "💬 AI Tutor", "📅 Planner", "📊 Progress", "⚙️ Settings"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Context Indicator
    if st.session_state.latest_material_text:
        st.success(f"📂 Memory: {st.session_state.get('last_filename', 'Unknown')}")
    else:
        st.warning("📂 Memory: Empty")

    # Quick Actions (Danger Zone)
    with st.expander("🗑️ Danger Zone"):
        if st.button("Reset All Memory", type="primary"):
            st.session_state.chat_agent.history = []
            st.session_state.latest_material_text = ""
            st.session_state.last_filename = ""
            st.rerun()

# --- 6. PAGE: DASHBOARD (HOME) ---
if menu == "🏠 Dashboard":
    st.title("Welcome back, Student!")
    st.markdown("Let's get productive. What would you like to achieve today?")
    
    # Hero Section using Columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        with st.container(border=True):
            st.header("📄 Summarize")
            st.markdown("Turn long PDFs into quick, digestible bullet points.")
            st.caption("Best for: Revisions")
    
    with col2:
        with st.container(border=True):
            st.header("💬 Chat")
            st.markdown("Ask specific questions to your private AI Tutor.")
            st.caption("Best for: Deep Dives")
            
    with col3:
        with st.container(border=True):
            st.header("📅 Plan")
            st.markdown("Generate a 4-week structured roadmap instantly.")
            st.caption("Best for: New Topics")
            
    st.divider()
    # Image with FIXED parameter
    st.image("https://www.intellectyx.com/wp-content/uploads/2025/03/AI-Agent-Useful-Case-Study-Understanding-the-Fundamentals-of-AI-Agents.webp",width = 1750)

# --- 7. PAGE: DOCUMENTS (UPLOAD) ---
elif menu == "📄 Documents":
    st.title("📄 Document Center")
    
    # --- MEMORY STATUS INDICATOR ---
    if st.session_state.latest_material_text:
        st.success(f"🧠 **Memory Active:** I am currently holding `{st.session_state.last_filename}` in memory.")
    else:
        st.info("Upload a document to begin.")

    # --- UPLOAD AREA ---
    # We allow the user to upload a file
    uploaded = st.file_uploader("Upload new file (PDF)", type=["pdf"], key="main_uploader")
    
    # Logic: Handle File Upload
    if uploaded:
        # Check if this is a new file OR if the user wants to re-process the same file
        # We check if the uploaded file size/name matches what we have
        is_new_file = (st.session_state.last_filename != uploaded.name)
        
        # We add a "Force Process" button in case the user wants to reload the same file
        if not is_new_file:
            st.warning(f"File `{uploaded.name}` is already in memory.")
            if st.button("🔄 Force Re-process this file"):
                is_new_file = True # Override
        
        if is_new_file:
            with st.status("🔄 Processing Document...", expanded=True) as status:
                st.write("📖 Reading PDF pages...")
                uploaded.seek(0) # Reset pointer
                raw_text = extract_text_from_file(uploaded)
                time.sleep(0.5) 
                
                # Check results
                if raw_text.startswith("ERROR"):
                    status.update(label="❌ Error Reading File", state="error")
                    st.error(f"Could not read PDF. {raw_text}")
                elif not raw_text.strip():
                    status.update(label="⚠️ Empty File", state="error")
                    st.error("The PDF seems empty! It might be a scanned image.")
                else:
                    # Success path
                    st.session_state.latest_material_text = raw_text
                    st.session_state.last_filename = uploaded.name
                    # Clear any old summary when a new file is loaded
                    if "last_summary" in st.session_state:
                        del st.session_state.last_summary
                    
                    status.update(label="✅ Ready!", state="complete", expanded=False)
                    st.toast("Document loaded successfully!", icon="✅")
                    st.rerun()

    st.divider()

    # --- DISPLAY CONTENT (From Memory) ---
    if st.session_state.latest_material_text:
        # File Info Card
        with st.container(border=True):
            col1, col2 = st.columns([0.1, 0.9])
            with col1:
                st.image("https://img.icons8.com/color/48/pdf.png", width=40)
            with col2:
                st.markdown(f"**Current File:** `{st.session_state.last_filename}`")
                st.caption(f"Character Count: {len(st.session_state.latest_material_text)}")
            
            # Action Buttons
            b_col1, b_col2 = st.columns(2)
            with b_col1:
                if st.button("✨ Generate Summary", type="primary", use_container_width=True):
                    with st.spinner("Analyzing text..."):
                        summary = st.session_state.summary_agent.summarize(st.session_state.latest_material_text)
                        st.session_state.last_summary = summary
            
            with b_col2:
                # Toggle to show/hide text content
                show_text = st.checkbox("Show Extracted Text (Preview)")

        # Text Preview Section
        if show_text:
            st.text_area("What the AI sees:", st.session_state.latest_material_text, height=200)

        # Summary Result Section
        if "last_summary" in st.session_state:
            st.markdown("### 📝 Executive Summary")
            st.markdown(f"""
            <div style="background-color: {theme['sidebar']}; padding: 20px; border-radius: 10px; border: 1px solid {theme['card_border']};">
                {st.session_state.last_summary}
            </div>
            """, unsafe_allow_html=True)

            
# --- 8. PAGE: AI TUTOR (CHAT) ---
elif menu == "💬 AI Tutor":
    st.title("💬 AI Tutor")
    
    # Header Context
    if st.session_state.latest_material_text:
        st.caption(f"Context: {st.session_state.last_filename}")
    else:
        st.warning("⚠️ No document loaded. I am answering from general knowledge.")

    # Chat Container
    chat_container = st.container(height=500)
    
    with chat_container:
        if not st.session_state.chat_agent.history:
            st.markdown("*No messages yet. Ask me anything!*")
        
        for turn in st.session_state.chat_agent.history:
            avatar = "🤖" if turn["role"] == "assistant" else "👤"
            with st.chat_message(turn["role"], avatar=avatar):
                st.write(turn["content"])

    # Input Area
    if prompt := st.chat_input("Ask a question about your exam..."):
        with chat_container:
            with st.chat_message("user", avatar="👤"):
                st.write(prompt)
            
            with st.chat_message("assistant", avatar="🤖"):
                with st.spinner("Thinking..."):
                    response = st.session_state.chat_agent.ask(
                        question=prompt, 
                        context_text=st.session_state.latest_material_text
                    )
                    st.write(response)

# --- 9. PAGE: PLANNER ---
elif menu == "📅 Planner":
    st.title("📅 Study Planner")
    st.markdown("Create a 4-week roadmap to master any topic.")
    
    with st.container(border=True):
        col1, col2 = st.columns([3, 1])
        with col1:
            topic = st.text_input("Enter Topic", placeholder="e.g. Machine Learning Basics")
        with col2:
            st.write("") # Spacer
            st.write("") # Spacer
            generate_btn = st.button("Generate Plan 🚀", type="primary", use_container_width=True)

    if generate_btn and topic:
        with st.status("🏗️ Building Roadmap...", expanded=True) as status:
            st.write("🔍 Analyzing complexity...")
            time.sleep(0.5)
            st.write("📅 Allocating weekly tasks...")
            roadmap = st.session_state.roadmap_agent.generate_plan(
                topic=topic, 
                material_text=st.session_state.latest_material_text
            )
            status.update(label="✅ Roadmap Created!", state="complete", expanded=False)
        
        st.markdown("### 🗓️ Your Personalized Plan")
        st.markdown(roadmap)

# --- 10. PAGE: PROGRESS ---
elif menu == "📊 Progress":
    st.title("📊 Progress Tracker")
    st.markdown("Keep track of your learning journey.")
    
    data = st.session_state.progress or {"topics": 0, "hours": 0, "completed": 0}
    
    # Top Level Metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("📘 Topics Covered", data.get("topics", 0), delta="+1")
    m2.metric("⏱️ Hours Studied", f"{data.get('hours', 0)}h", delta="+2h")
    m3.metric("🏆 Completion Rate", f"{data.get('completed', 0)}%")
    
    st.divider()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Update Stats")
        with st.form("progress_form"):
            new_topics = st.number_input("Topics", value=int(data.get("topics", 0)))
            new_hours = st.number_input("Hours", value=int(data.get("hours", 0)))
            new_completed = st.slider("Completion %", 0, 100, int(data.get("completed", 0)))
            
            if st.form_submit_button("Save Updates"):
                st.session_state.progress = {"topics": new_topics, "hours": new_hours, "completed": new_completed}
                save_progress(st.session_state.progress)
                st.toast("Progress saved!", icon="🎉")
                st.rerun()

    with col2:
        st.subheader("Visual Growth")
        # Visual Progress Bar
        st.write("Overall Course Completion")
        st.progress(int(data.get("completed", 0)) / 100)
        
        # Chart
        st.line_chart({"Progress": [10, 25, 40, 55, int(data.get("completed", 0))]})

# --- 11. PAGE: SETTINGS / DEV ---
elif menu == "⚙️ Settings":
    st.title("⚙️ Settings & Developer Tools")
    
    with st.expander("🤖 Model Configuration", expanded=True):
        st.info(f"Current Model: **{st.session_state.chat_agent.model}**")
        new_model = st.text_input("Change Ollama Model Name", value=st.session_state.chat_agent.model)
        if st.button("Update Model"):
            st.session_state.chat_agent.model = new_model
            st.session_state.summary_agent.model = new_model
            st.session_state.roadmap_agent.model = new_model
            st.success(f"Agents updated to use {new_model}")

    with st.expander("🔌 Connection Test"):
        if st.button("Ping Ollama Server"):
            import requests
            try:
                # Simple ping with the CURRENT model name
                res = requests.post("http://localhost:11434/api/generate", 
                                  json={"model": new_model, "prompt": "hi", "stream": False})
                if res.status_code == 200:
                    st.success("✅ Connection Verified! Server is running.")
                else:
                    st.error(f"❌ Server Error: {res.text}")
            except Exception as e:
                st.error(f"❌ Connection Failed: {e}")

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: grey;'>© 2025 AI Study Assistant | Built for Human-AI Interaction</div>", unsafe_allow_html=True)