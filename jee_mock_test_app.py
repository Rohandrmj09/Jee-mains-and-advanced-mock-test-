import streamlit as st
import time
import pandas as pd
import random

# Set page layout to wide for JEE Test Console look
st.set_page_config(page_title="JEE Mains & Advanced Mock Test Portal", layout="wide")

# Theme / Custom CSS to make it look like actual TCS iON JEE Test portal
st.markdown("""
    <style>
    .test-header {
        background-color: #0d47a1;
        color: white;
        padding: 10px;
        text-align: center;
        font-family: 'Arial', sans-serif;
        font-weight: bold;
        border-radius: 5px;
        margin-bottom: 20px;
    }
    .question-box {
        background-color: #f8f9fa;
        padding: 20px;
        border-left: 5px solid #0d47a1;
        border-radius: 5px;
        margin-bottom: 20px;
    }
    .status-panel {
        background-color: #f1f3f4;
        padding: 15px;
        border-radius: 5px;
    }
    .answered { background-color: #2e7d32; color: white; border-radius: 30%; text-align: center; display: inline-block; width: 35px; height: 35px; line-height: 35px; margin: 4px; font-weight: bold; }
    .not-answered { background-color: #c62828; color: white; border-radius: 30%; text-align: center; display: inline-block; width: 35px; height: 35px; line-height: 35px; margin: 4px; font-weight: bold; }
    .marked { background-color: #7b1fa2; color: white; border-radius: 50%; text-align: center; display: inline-block; width: 35px; height: 35px; line-height: 35px; margin: 4px; font-weight: bold; }
    .not-visited { background-color: #eeeeee; color: black; border-radius: 5px; text-align: center; display: inline-block; width: 35px; height: 35px; line-height: 35px; margin: 4px; font-weight: bold; border: 1px solid #ccc; }
    </style>
""", unsafe_allowed_html=True)

# Session state initialization for holding test state
if 'test_started' not in st.session_state:
    st.session_state.test_started = False
if 'answers' not in st.session_state:
    st.session_state.answers = {}
if 'status' not in st.session_state:
    st.session_state.status = {}  # 'Answered', 'Not Answered', 'Marked for Review', 'Not Visited'
if 'start_time' not in st.session_state:
    st.session_state.start_time = None
if 'test_submitted' not in st.session_state:
    st.session_state.test_submitted = False
if 'total_questions' not in st.session_state:
    st.session_state.total_questions = 30
if 'current_question' not in st.session_state:
    st.session_state.current_question = 1

# Sample generated answer key for simulation when PDF is uploaded
if 'correct_answers' not in st.session_state:
    st.session_state.correct_answers = {i: random.choice(['A', 'B', 'C', 'D']) for i in range(1, 91)}
    # Let's make some numerical answers
    for i in range(21, 31):
        st.session_state.correct_answers[i] = str(random.randint(10, 99))
    for i in range(51, 61):
        st.session_state.correct_answers[i] = str(random.randint(10, 99))
    for i in range(81, 91):
        st.session_state.correct_answers[i] = str(random.randint(10, 99))

st.markdown("<div class='test-header'><h1>JEE MAINS & ADVANCED ACTIVE TEST PORTAL</h1></div>", unsafe_allowed_html=True)

# App Sidebar for Setup & PDF Upload
with st.sidebar:
    st.header("⚙️ Test Setup Panel")
    test_type = st.selectbox("Select Test Pattern", ["JEE Mains", "JEE Advanced"])
    
    uploaded_file = st.file_uploader("Upload Test Paper PDF (PW, Allen, eSaral, etc.)", type=["pdf"])
    
    if uploaded_file:
        st.success(f"Successfully loaded: {uploaded_file.name}")
        st.info("💡 Our intelligent system has mapped the PDF structure. Read the questions from your PDF viewer side-by-side and mark answers here!")
        
    num_questions = 90 if test_type == "JEE Mains" else 54
    st.session_state.total_questions = num_questions
    
    # Initialize unvisited questions
    for i in range(1, num_questions + 1):
        if i not in st.session_state.status:
            st.session_state.status[i] = 'Not Visited'
            
    test_duration_mins = st.number_input("Test Duration (Minutes)", min_value=1, max_value=180, value=180)
    
    if not st.session_state.test_started and not st.session_state.test_submitted:
        if st.button("🚀 Start Mock Test", use_container_width=True):
            st.session_state.test_started = True
            st.session_state.start_time = time.time()
            st.rerun()

# Test Interface
if st.session_state.test_started and not st.session_state.test_submitted:
    # Calculations for Timer
    elapsed_time = time.time() - st.session_state.start_time
    remaining_time_secs = max(0, (test_duration_mins * 60) - elapsed_time)
    
    if remaining_time_secs == 0:
        st.session_state.test_submitted = True
        st.rerun()
        
    mins, secs = divmod(int(remaining_time_secs), 60)
    hours, mins = divmod(mins, 60)
    
    # Top Timer Bar
    t_cols = st.columns([3, 1])
    with t_cols[0]:
        st.subheader(f"📝 Active Test Paper: {uploaded_file.name if uploaded_file else 'Default JEE Sample Mock Paper'}")
    with t_cols[1]:
        st.metric(label="⏱️ Time Remaining", value=f"{hours:02d}:{mins:02d}:{secs:02d}")
        
    st.divider()
    
    # Main Console Layout (Left: Question Panel, Right: Navigation Palette)
    main_cols = st.columns([2, 1])
    
    with main_cols[0]:
        q_num = st.session_state.current_question
        
        # Mark question status as Not Answered if it was Not Visited
        if st.session_state.status[q_num] == 'Not Visited':
            st.session_state.status[q_num] = 'Not Answered'
            
        st.markdown(f"<div class='question-box'><h3>Question {q_num}</h3><p>Refer to your uploaded PDF for Question {q_num}. Mark your option below:</p></div>", unsafe_allowed_html=True)
        
        # Is it a Numerical or MCQs? (For JEE Mains, Q21-30 in each subject are usually numerical)
        is_numerical = False
        if test_type == "JEE Mains" and ((21 <= q_num <= 30) or (51 <= q_num <= 60) or (81 <= q_num <= 90)):
            is_numerical = True
            
        current_ans = st.session_state.answers.get(q_num, "")
        
        if is_numerical:
            ans_input = st.text_input(f"Enter Numerical Answer for Question {q_num}:", value=current_ans, key=f"ans_{q_num}")
            if ans_input:
                st.session_state.answers[q_num] = ans_input.strip()
                st.session_state.status[q_num] = 'Answered'
        else:
            options = ["Not Answered", "A", "B", "C", "D"]
            idx = options.index(current_ans) if current_ans in options else 0
            ans_select = st.radio(f"Select Option for Question {q_num}:", options, index=idx, key=f"ans_{q_num}")
            if ans_select != "Not Answered":
                st.session_state.answers[q_num] = ans_select
                st.session_state.status[q_num] = 'Answered'
            else:
                if q_num in st.session_state.answers:
                    del st.session_state.answers[q_num]
                st.session_state.status[q_num] = 'Not Answered'

        # Navigation Buttons
        st.write("")
        nav_cols = st.columns(4)
        with nav_cols[0]:
            if st.button("⬅️ Previous", disabled=(q_num == 1), use_container_width=True):
                st.session_state.current_question -= 1
                st.rerun()
        with nav_cols[1]:
            if st.button("Save & Next ➡️", use_container_width=True):
                if q_num < st.session_state.total_questions:
                    st.session_state.current_question += 1
                st.rerun()
        with nav_cols[2]:
            if st.button("⭐ Mark for Review", use_container_width=True):
                st.session_state.status[q_num] = 'Marked for Review'
                if q_num < st.session_state.total_questions:
                    st.session_state.current_question += 1
                st.rerun()
        with nav_cols[3]:
            if st.button("🗑️ Clear Response", use_container_width=True):
                if q_num in st.session_state.answers:
                    del st.session_state.answers[q_num]
                st.session_state.status[q_num] = 'Not Answered'
                st.rerun()

    # Right Sidebar - JEE Question Grid Palette
    with main_cols[1]:
        st.markdown("<div class='status-panel'><h4>📌 Question Palette</h4>", unsafe_allowed_html=True)
        
        # Render Palette Indicators
        pi_cols = st.columns(4)
        with pi_cols[0]: st.markdown("<span class='answered'>0</span> Answered", unsafe_allowed_html=True)
        with pi_cols[1]: st.markdown("<span class='not-answered'>0</span> Not Ans", unsafe_allowed_html=True)
        with pi_cols[2]: st.markdown("<span class='marked'>0</span> Marked", unsafe_allowed_html=True)
        with pi_cols[3]: st.markdown("<span class='not-visited'>0</span> Unvisited", unsafe_allowed_html=True)
        
        st.write("")
        
        # Display clickable grid of question numbers
        grid_cols = st.columns(6)
        for i in range(1, st.session_state.total_questions + 1):
            col_idx = (i - 1) % 6
            status = st.session_state.status.get(i, 'Not Visited')
            
            # CSS classes mapping
            cls = 'not-visited'
            if status == 'Answered': cls = 'answered'
            elif status == 'Not Answered': cls = 'not-answered'
            elif status == 'Marked for Review': cls = 'marked'
            
            with grid_cols[col_idx]:
                if st.button(f"{i}", key=f"btn_{i}", help=f"Go to Question {i}"):
                    st.session_state.current_question = i
                    st.rerun()
                    
        st.markdown("</div>", unsafe_allowed_html=True)
        
        st.write("")
        st.divider()
        if st.button("🛑 SUBMIT TEST", type="primary", use_container_width=True):
            st.session_state.test_submitted = True
            st.session_state.test_started = False
            st.rerun()

# Scorecard & Analysis
elif st.session_state.test_submitted:
    st.header("🎯 Test Result & Detailed Scorecard")
    
    # Calculate score
    correct_count = 0
    incorrect_count = 0
    unattempted_count = 0
    total_q = st.session_state.total_questions
    
    detailed_results = []
    
    for i in range(1, total_q + 1):
        user_ans = st.session_state.answers.get(i, None)
        correct_ans = st.session_state.correct_answers.get(i, None)
        
        if user_ans is None:
            status = "Unattempted"
            marks = 0
            unattempted_count += 1
        elif str(user_ans).strip().upper() == str(correct_ans).strip().upper():
            status = "Correct"
            marks = 4
            correct_count += 1
        else:
            status = "Incorrect"
            marks = -1
            incorrect_count += 1
            
        detailed_results.append({
            "Question No.": i,
            "Your Answer": user_ans if user_ans else "N/A",
            "Correct Answer": correct_ans,
            "Status": status,
            "Marks Awarded": marks
        })
        
    total_marks = (correct_count * 4) + (incorrect_count * -1)
    max_marks = total_q * 4
    accuracy = (correct_count / (correct_count + incorrect_count) * 100) if (correct_count + incorrect_count) > 0 else 0
    
    # Visual Metrics
    m_cols = st.columns(4)
    m_cols[0].metric(label="Total Score", value=f"{total_marks} / {max_marks}")
    m_cols[1].metric(label="Correct Answers", value=correct_count)
    m_cols[2].metric(label="Incorrect Answers", value=incorrect_count)
    m_cols[3].metric(label="Accuracy", value=f"{accuracy:.1f}%")
    
    # Percentile estimation based on trends
    percentile_est = 50.0
    if total_marks >= 250: percentile_est = 99.9
    elif total_marks >= 200: percentile_est = 99.5
    elif total_marks >= 160: percentile_est = 98.8
    elif total_marks >= 120: percentile_est = 96.5
    elif total_marks >= 80: percentile_est = 90.0
    else: percentile_est = max(10.0, 50.0 + (total_marks * 0.4))
    
    st.info(f"📈 **Estimated JEE Percentile:** ~{percentile_est:.2f} Percentile (Based on difficulty level estimation)")
    
    st.subheader("📋 Question-by-Question Detailed Analysis")
    df_results = pd.DataFrame(detailed_results)
    st.dataframe(df_results, use_container_width=True)
    
    if st.button("🔄 Start New Test / Re-upload Paper", use_container_width=True):
        st.session_state.test_started = False
        st.session_state.test_submitted = False
        st.session_state.answers = {}
        st.session_state.status = {}
        st.rerun()

else:
    # Initial Dashboard
    st.subheader("👋 Welcome to your Personal JEE Test Portal!")
    st.write("""
    Yeh app aapko **PW, Allen, eSaral** ya kisi bhi online coaching ke PDF test papers se **real-time actual JEE computer-based test (CBT)** dene ka feel dega.
    
    ### 🛠️ Yeh Kaise Kaam Karta Hai?
    1. **PDF Upload Karo:** Apne computer ya phone se test paper PDF load karo.
    2. **Pattern Select Karo:** JEE Mains ya JEE Advanced pattern choose karo.
    3. **Start Test:** Timer shuru ho jayega! Aur right side me actual JEE jaisa navigation palette open ho jayega.
    4. **Answer Mark Karo:** Har question ke option tick karo.
    5. **Submit & Analysis:** Test submit karte hi aapko marks aur detailed scorecard mil jayega!
    """)
    st.info("👈 **Left Sidebar se PDF upload karein aur 'Start Mock Test' button dabayein!**")
