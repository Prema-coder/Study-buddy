import streamlit as st
from study_buddy_core import AIStudyBuddy # Import your updated class

# --- 1. CONFIGURATION AND INITIALIZATION ---
st.set_page_config(page_title="AI-Powered Study Buddy", layout="wide", initial_sidebar_state="auto")

# Initialize the AI model once and cache it
@st.cache_resource
def initialize_buddy():
    buddy = AIStudyBuddy()
    if not buddy.client:
        st.error("🚨 Failed to initialize AI Client. Please check your API key.")
    return buddy

buddy = initialize_buddy()

st.title("🧠 AI-Powered Study Buddy: Conversational Tutor")
st.markdown("---")

# --- Initialize Streamlit Session State for Chat ---
if 'chat_active' not in st.session_state:
    st.session_state.chat_active = False
if 'chat_topic' not in st.session_state:
    st.session_state.chat_topic = ""
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []


# --- 2. LAYOUT: TABS FOR FEATURES ---
tab1, tab2, tab3, tab4 = st.tabs(["💬 Conversational Tutor", "💡 Explain a Concept", "📜 Summarize My Notes", "📝 Generate Quizzes/Flashcards"])


# --- TAB 1: CONVERSATIONAL TUTOR ---
with tab1:
    st.header("Chat with Your AI Tutor")
    
    # Topic setup and starting the chat
    if not st.session_state.chat_active:
        topic_input = st.text_input("Enter the subject you want to discuss:", 
                                     placeholder="e.g., Photosynthesis, Python Programming, WWII")
        if st.button("Start New Chat", type="primary"):
            if topic_input and buddy.client:
                st.session_state.chat_topic = topic_input
                welcome_message = buddy.start_chat(topic_input)
                st.session_state.chat_active = True
                st.session_state.chat_history = [("Tutor", welcome_message)]
                # Rerun to update the interface
                st.rerun()
            elif not topic_input:
                st.warning("Please enter a topic to start the chat.")
    
    # Active Chat Interface
    if st.session_state.chat_active:
        st.subheader(f"Topic: {st.session_state.chat_topic}")
        
        # Display chat history
        chat_placeholder = st.container()
        with chat_placeholder:
            for role, text in st.session_state.chat_history:
                if role == "User":
                    st.chat_message("user").write(text)
                else:
                    st.chat_message("assistant").write(text)

        # User Input and Sending Message
        user_input = st.chat_input("Ask a follow-up question or dive deeper...")
        
        if user_input:
            st.session_state.chat_history.append(("User", user_input))
            
            with st.spinner('Tutor is thinking...'):
                response = buddy.send_chat_message(user_input)
                st.session_state.chat_history.append(("Tutor", response))
            
            # Rerun to display the new messages
            st.rerun() 
# --- TAB 2: EXPLAIN A CONCEPT (Unchanged) ---
with tab2:
    st.header("Simplify Complex Topics")
    
    topic = st.text_input("Enter the Topic:", placeholder="e.g., Quantum Entanglement")
    level = st.selectbox("Explain it like I'm a:", 
                         ["middle school student", "high school student", "university student"],
                         index=1, key="level_explain")
    
    if st.button("Get Simplified Explanation", type="primary"):
        if topic and buddy.client:
            with st.spinner(f'Generating simplified explanation...'):
                explanation = buddy.explain_concept(topic, target_level=level)
                st.subheader(f"✨ Explanation for: {topic}")
                st.markdown(explanation)
        elif not topic:
            st.warning("Please enter a topic to explain.")


# --- TAB 3: SUMMARIZE NOTES (Unchanged) ---
with tab3:
    st.header("Get the Gist in Seconds")
    
    notes = st.text_area("Paste Your Study Notes Here:", height=300, 
                         placeholder="Paste your long notes...", key="notes_summary")
    format_style = st.selectbox("Summary Format:", 
                                ["bullet points", "a single, concise paragraph", "numbered list of key facts"], key="format_summary")
    
    if st.button("Summarize My Notes", type="primary"):
        if notes and buddy.client:
            with st.spinner('Reading and summarizing notes...'):
                summary = buddy.summarize_notes(notes, format_style=format_style)
                st.subheader("📚 Concise Summary:")
                st.markdown(summary)
        elif not notes:
            st.warning("Please paste some notes to summarize.")


# --- TAB 4: GENERATE QUIZ/FLASHCARDS (Unchanged) ---
with tab4:
    st.header("Test Your Knowledge")
    
    quiz_content = st.text_area("Content for Quiz/Flashcards:", height=200, 
                                placeholder="Paste notes OR enter a topic like 'Mitosis'.", key="quiz_content")
    
    col_type, col_count = st.columns(2)
    
    output_type = col_type.radio("Output Type:", ["quiz", "flashcards"], key="quiz_type")
    count = col_count.slider("Number of Questions/Cards:", min_value=1, max_value=10, value=5, key="quiz_count")
    
    if st.button(f"Generate {output_type.capitalize()}", type="primary"):
        if quiz_content and buddy.client:
            with st.spinner(f'Generating {count} {output_type} based on content...'):
                test_material = buddy.generate_quiz(quiz_content, count=count, output_type=output_type)
                st.subheader(f"📝 Generated {output_type.capitalize()}:")
                st.markdown(test_material)
        elif not quiz_content:
            st.warning("Please provide content to generate test material.")