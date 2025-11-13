import streamlit as st
import time
from services import AuthService, LessonService, ProgressService, DashboardService

# --- 1. Initialize Services ---
@st.cache_resource
def init_services():
    auth_service = AuthService()
    lesson_service = LessonService()
    progress_service = ProgressService()
    dashboard_service = DashboardService()
    return auth_service, lesson_service, progress_service, dashboard_service

auth_service, lesson_service, progress_service, dashboard_service = init_services()

# --- 2. Session State Management ---
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = 'login'
if 'current_quiz' not in st.session_state:
    st.session_state.current_quiz = None
if 'current_q_index' not in st.session_state:
    st.session_state.current_q_index = 0
if 'quiz_answers' not in st.session_state:
    st.session_state.quiz_answers = {}
if 'quiz_lesson_id' not in st.session_state:
    st.session_state.quiz_lesson_id = None

# --- 3. Page Navigation Functions ---
def go_to(page_name):
    st.session_state.page = page_name

def start_quiz(lesson_id):
    """[MODIFIED] Load quiz data and initialize answer dictionary."""
    st.session_state.current_quiz = lesson_service.get_quiz_data(lesson_id)
    if st.session_state.current_quiz:
        st.session_state.current_q_index = 0
        st.session_state.quiz_lesson_id = lesson_id
        # Pre-populate answers with None
        st.session_state.quiz_answers = {
            q['question']['question_id']: None 
            for q in st.session_state.current_quiz['questions']
        }
        go_to('quiz')
    else:
        st.error("Could not load quiz for this lesson.")

def go_to_dashboard():
    """[MODIFIED] Safely clear all quiz state."""
    st.session_state.current_quiz = None
    st.session_state.current_q_index = 0
    st.session_state.quiz_answers = {}
    st.session_state.quiz_lesson_id = None
    go_to('dashboard')

# --- 4. Render Pages ---

# ==== LOGIN / REGISTER PAGE (No Changes) ====
def render_login_page():
    st.title("Smart Micro-Learning Mentor")
    
    with st.expander("Login", expanded=True):
        with st.form("login_form"):
            username = st.text_input("Username", value="student")
            password = st.text_input("Password", type="password", value="123")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                user = auth_service.login(username, password)
                if user:
                    st.session_state.user = user
                    go_to('dashboard')
                    st.rerun()
                else:
                    st.error("Invalid username or password")

    with st.expander("Register"):
        with st.form("register_form"):
            reg_user = st.text_input("New Username")
            reg_email = st.text_input("New Email")
            reg_pass = st.text_input("New Password", type="password")
            reg_submitted = st.form_submit_button("Register")
            
            if reg_submitted:
                if not reg_user or not reg_email or not reg_pass:
                    st.error("Please fill all fields.")
                else:
                    user = auth_service.register(reg_user, reg_email, reg_pass)
                    if user:
                        st.success("Registration successful! Please login.")
                        time.sleep(1)
                    else:
                        st.error("Username or email already exists")

# ==== DASHBOARD PAGE (Corrected) ====
def render_dashboard_page():
    st.title(f"Welcome, {st.session_state.user['username']}!")
    
    st.header("📈 Module Progress")
    st.caption("Your mastery score is calculated based on all questions you've answered in each module.")
    gauges = dashboard_service.get_progress_gauges(st.session_state.user['user_id'])
    cols = st.columns(len(gauges) or 1)
    for i, fig in enumerate(gauges):
        with cols[i]:
            st.plotly_chart(fig, use_container_width=True)

    st.divider()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📚 Learning Modules")
        st.caption("Select a lesson to start a quiz.")
        modules = lesson_service.get_modules()
        
        for mod in modules:
            with st.expander(f"**{mod['title']}** - {mod['description']}"):
                lessons = lesson_service.get_lessons_for_module(mod['module_id'])
                if not lessons:
                    st.caption("No lessons in this module yet.")
                    continue
                
                easy_lessons = [l for l in lessons if l['difficulty'] == 'Easy']
                medium_lessons = [l for l in lessons if l['difficulty'] == 'Medium']
                hard_lessons = [l for l in lessons if l['difficulty'] == 'Hard']
                
                def render_lesson_list(lesson_list):
                    for les in lesson_list:
                        sub_col1, sub_col2 = st.columns([3, 1])
                        with sub_col1:
                            st.markdown(f"**{les['title']}**")
                        with sub_col2:
                            st.button(f"Start Quiz", key=les['lesson_id'], 
                                      on_click=start_quiz, args=(les['lesson_id'],),
                                      use_container_width=True)
                
                if easy_lessons:
                    st.subheader("🟩 Easy")
                    render_lesson_list(easy_lessons)

                if medium_lessons:
                    st.subheader("🟨 Medium")
                    render_lesson_list(medium_lessons)
                
                if hard_lessons:
                    st.subheader("🟥 Hard")
                    render_lesson_list(hard_lessons)

    with col2:
        st.header("🧠 AI Analysis")
        st.caption("A detailed breakdown of your incorrect answers.")
        
        # [NEW] Detailed, expandable AI Analysis
        analysis_data = dashboard_service.get_misconception_analysis(st.session_state.user['user_id'])
        
        if not analysis_data:
            st.info("No misconceptions detected yet. Keep learning!")
        else:
            for label, items in analysis_data.items():
                with st.expander(f"**{label}** (Detected {len(items)}x)"):
                    for item in items:
                        st.markdown(f"**Question:** {item['question']}")
                        st.error(f"**Your Answer:** {item['user_answer']}")
                        st.success(f"**Correct Answer:** {item['correct_answer']}")
                        st.warning(f"**AI Explanation:** {item['explanation']}")
                        st.divider()


# ==== QUIZ PAGE (Corrected) ====
def render_quiz_page():
    if st.button("⬅️ Quit to Dashboard"):
        go_to_dashboard()
        st.rerun()

    quiz = st.session_state.current_quiz
    q_idx = st.session_state.current_q_index
    
    if not quiz:
        st.error("Quiz not found.")
        go_to_dashboard()
        st.rerun()
        return
        
    num_questions = len(quiz['questions'])
    q_data = quiz['questions'][q_idx]
    question = q_data['question']
    question_id = question['question_id']
    options = q_data['options']

    st.subheader(f"Quiz: {quiz['quiz']['title']}")
    st.progress((q_idx + 1) / num_questions, text=f"Question {q_idx + 1} of {num_questions}")
    
    st.write(f"#### {question['question_text']}")
    
    # --- Answer Radio ---
    option_map = {opt['option_text']: opt['option_id'] for opt in options}
    
    # Find the index of the saved answer, if it exists
    saved_option_id = st.session_state.quiz_answers.get(question_id)
    saved_option_index = None
    if saved_option_id:
        try:
            saved_option_text = next(opt['option_text'] for opt in options if opt['option_id'] == saved_option_id)
            saved_option_index = list(option_map.keys()).index(saved_option_text)
        except (StopIteration, ValueError):
            pass 

    # Create the radio button
    user_choice_text = st.radio(
        "Select an option:", 
        list(option_map.keys()), 
        index=saved_option_index, 
        key=f"q_radio_{question_id}" # Unique key
    )

    # --- Save Answer to State ---
    if user_choice_text:
        st.session_state.quiz_answers[question_id] = option_map[user_choice_text]

    st.divider()

    # --- Navigation Buttons ---
    col1, col2, col3 = st.columns([1, 1, 1])
    
    # "Previous" Button
    if q_idx > 0:
        if col1.button("⬅️ Previous", use_container_width=True):
            st.session_state.current_q_index -= 1
            st.rerun()
    
    # "Next" Button
    if q_idx < num_questions - 1:
        if col3.button("Next ➡️", use_container_width=True):
            st.session_state.current_q_index += 1
            st.rerun()
            
    # "Submit" Button
    if q_idx == num_questions - 1:
        # Check if all *previous* answers are filled
        all_answered = True
        for qid, ans in st.session_state.quiz_answers.items():
            if ans is None:
                all_answered = False

        if col3.button("✅ Submit Quiz", type="primary", use_container_width=True):
            if not all_answered:
                st.error("Please go back and answer all questions before submitting.")
            else:
                # All answers are filled, submit the quiz
                with st.spinner("Submitting and analyzing your answers..."):
                    
                    score, total_possible = progress_service.submit_quiz_bulk(
                        st.session_state.user['user_id'],
                        st.session_state.quiz_lesson_id,
                        st.session_state.quiz_answers
                    )
                    
                    st.success(f"Quiz Submitted! You scored {score} / {total_possible}.")
                    st.balloons()
                    time.sleep(3)
                    go_to_dashboard()
                    st.rerun()

# --- 5. MAIN ROUTER (No Changes) ---
if not st.session_state.user:
    render_login_page()
else:
    st.sidebar.header(f"Logged in as: {st.session_state.user['username']}")
    if st.sidebar.button("Dashboard"):
        go_to_dashboard()
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.session_state.page = 'login'
        st.rerun()
    
    if st.session_state.page == 'dashboard':
        render_dashboard_page()
    elif st.session_state.page == 'quiz':
        render_quiz_page()
    else:
        render_login_page()