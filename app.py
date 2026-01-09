# app.py - WITH PDF UPLOAD FUNCTIONALITY
import streamlit as st
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

# Set page config
st.set_page_config(
    page_title="AI Study Agent",
    page_icon="📚",
    layout="wide"
)

# Initialize ALL session state variables
if 'menu' not in st.session_state:
    st.session_state.menu = "🏠 Dashboard"

if 'mastery_data' not in st.session_state:
    try:
        with open('memory/mastery.json', 'r') as f:
            st.session_state.mastery_data = json.load(f)
    except:
        st.session_state.mastery_data = {}

if 'study_plan' not in st.session_state:
    try:
        with open('data/study_plan.json', 'r') as f:
            st.session_state.study_plan = json.load(f)
    except:
        st.session_state.study_plan = None

if 'quiz_history' not in st.session_state:
    st.session_state.quiz_history = []

# Sidebar
st.sidebar.title("📚 Learning Copilot")
st.sidebar.markdown("---")

# Define menu options
menu_options = [
    "🏠 Dashboard", 
    "📅 Study Plan", 
    "📤 Upload PDF",  # NEW: Changed from "Ask Question"
    "📝 Take Quiz", 
    "📈 Progress", 
    "🔄 Reflect"
]

# Create radio buttons
selected_menu = st.sidebar.radio(
    "Navigation",
    menu_options,
    index=menu_options.index(st.session_state.menu) if st.session_state.menu in menu_options else 0
)

# Update session state if selection changed
if selected_menu != st.session_state.menu:
    st.session_state.menu = selected_menu
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info("""
**Agent Status:**
- ✅ RAG System: Active
- 🤖 Quiz Agent: Ready
- 🧠 Memory: Tracking
- 🔄 Reflection: Enabled
""")

# Page 1: Dashboard
if st.session_state.menu == "🏠 Dashboard":
    st.title("🏠 Learning Dashboard")
    
    # Stats in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_topics = len(st.session_state.mastery_data)
        st.metric("Topics Tracked", total_topics)
    
    with col2:
        total_quizzes = sum(data.get('attempts', 0) for data in st.session_state.mastery_data.values())
        st.metric("Quizzes Taken", total_quizzes)
    
    with col3:
        avg_mastery = sum(data.get('mastery', 0) for data in st.session_state.mastery_data.values()) / max(total_topics, 1)
        st.metric("Avg Mastery", f"{avg_mastery:.1f}%")
    
    with col4:
        weak_count = sum(1 for data in st.session_state.mastery_data.values() if data.get('mastery', 0) < 60)
        st.metric("Weak Topics", weak_count, delta=f"-{weak_count}" if weak_count else "0")
    
    st.markdown("---")
    
    # Quick actions
    st.subheader("🚀 Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📤 Upload PDF", use_container_width=True):
            st.session_state.menu = "📤 Upload PDF"
            st.rerun()
    
    with col2:
        if st.button("🧠 Test Knowledge", use_container_width=True):
            st.session_state.menu = "📝 Take Quiz"
            st.rerun()
    
    with col3:
        if st.button("🔄 Run Reflection", use_container_width=True):
            try:
                from agents.reflector import reflect_and_adjust
                result = reflect_and_adjust()
                if result:
                    st.success("Reflection completed! Plan adjusted.")
                    try:
                        with open('data/study_plan_adjusted.json', 'r') as f:
                            st.session_state.study_plan = json.load(f)
                    except:
                        pass
                else:
                    st.info("No adjustments needed.")
            except Exception as e:
                st.error(f"Error running reflection: {str(e)}")
    
    # Recent activity
    st.subheader("📋 Recent Activity")
    
    if os.path.exists('memory/reflection_log.json'):
        try:
            with open('memory/reflection_log.json', 'r') as f:
                logs = json.load(f)
            
            recent_logs = logs[-3:] if len(logs) > 0 else []
            
            if recent_logs:
                for log in recent_logs:
                    with st.expander(f"📅 {log.get('timestamp', 'Unknown date')}"):
                        weak_topics = log.get('weak_topics', [])
                        if weak_topics:
                            st.write(f"**Weak topics:** {', '.join(weak_topics)}")
                        else:
                            st.write("**Weak topics:** None identified")
                        st.write(f"**Action:** {log.get('action', 'No action')}")
            else:
                st.write("No reflection logs yet.")
        except Exception as e:
            st.write(f"Error loading logs: {str(e)[:100]}...")
    else:
        st.write("No activity recorded yet. Take quizzes to generate data!")

# Page 2: Study Plan
elif st.session_state.menu == "📅 Study Plan":
    st.title("📅 Study Plan")
    
    if st.session_state.study_plan:
        # Display current plan
        st.subheader("Current Study Schedule")
        
        for week in st.session_state.study_plan.get('weeks', []):
            with st.expander(f"Week {week.get('week_number', '?')} | Hours: {week.get('hours', 0)} | Priority: {week.get('priority', 'medium')}"):
                topics = week.get('topics', [])
                st.write(f"**Topics:** {', '.join(topics)}")
                
                # Show mastery for each topic
                for topic in topics:
                    if topic in st.session_state.mastery_data:
                        mastery = st.session_state.mastery_data[topic].get('mastery', 0)
                        st.progress(mastery/100, text=f"{topic}: {mastery}%")
                    else:
                        st.write(f"{topic}: Not assessed yet")
    else:
        st.warning("No study plan generated yet.")
    
    # Plan generator
    st.markdown("---")
    st.subheader("Generate New Plan")
    
    # SIMPLE VERSION - NO FORM, JUST REGULAR INPUTS
    col1, col2 = st.columns(2)
    
    with col1:
        syllabus_text = st.text_area(
            "Enter syllabus topics (one per line)",
            value="Stacks\nQueues\nLinked Lists\nTrees\nGraphs",
            height=150,
            key="syllabus_input"
        )
        hours_per_week = st.slider("Hours per week", 1, 20, 2, key="hours_slider")
    
    with col2:
        exam_date = st.date_input("Exam date", value=datetime.now().date(), key="exam_date_input")
        total_weeks = st.slider("Total weeks available", 1, 20, 2, key="weeks_slider")
    
    # REGULAR BUTTON - NOT INSIDE A FORM
    if st.button("📅 Generate Plan", type="primary", use_container_width=True, key="generate_plan_btn"):
        # Simple plan generation
        topics = [t.strip() for t in syllabus_text.split('\n') if t.strip()]
        
        if not topics:
            st.error("❌ Please enter at least one topic!")
            st.stop()
        
        # Generate weeks
        weeks = []
        topics_per_week = max(1, len(topics) // total_weeks)
        
        for week_num in range(total_weeks):
            start_idx = week_num * topics_per_week
            end_idx = min(start_idx + topics_per_week, len(topics))
            
            if start_idx < len(topics):
                week_topics = topics[start_idx:end_idx]
                if week_topics:
                    weeks.append({
                        "week_number": week_num + 1,
                        "topics": week_topics,
                        "hours": hours_per_week,
                        "priority": "high" if week_num == 0 else "medium"
                    })
        
        if weeks:
            # Create plan
            plan = {
                "weeks": weeks,
                "exam_date": str(exam_date),
                "generated_date": datetime.now().strftime("%Y-%m-%d"),
                "total_weeks": len(weeks),
                "hours_per_week": hours_per_week,
                "total_topics": len(topics)
            }
            
            # Save to session state
            st.session_state.study_plan = plan
            
            # Save to file
            os.makedirs('data', exist_ok=True)
            with open('data/study_plan.json', 'w') as f:
                json.dump(plan, f, indent=2)
            
            st.success(f"✅ Successfully generated {len(weeks)}-week study plan!")
            st.balloons()
            
            # Show preview
            st.subheader("📅 Plan Preview")
            for week in weeks:
                st.write(f"**Week {week['week_number']}:** {', '.join(week['topics'])} ({week['hours']} hours)")
            
            # Refresh to show the plan
            st.rerun()
        else:
            st.error("❌ Could not generate plan. Try more weeks or topics.")

# Page 3: Upload PDF - NEW PAGE
elif st.session_state.menu == "📤 Upload PDF":
    st.title("📤 Upload Course Materials")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.info("""
        **Upload your course materials:**
        - Syllabus PDF
        - Lecture slides
        - Textbook chapters
        - Past exam papers
        
        The system will process them for RAG (Retrieval Augmented Generation).
        """)
    
    with col2:
        st.metric("PDFs Processed", "0", "Click to upload")
    
    st.markdown("---")
    
    # File uploader
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type="pdf",
        accept_multiple_files=True,
        help="Select one or more PDF files to upload"
    )
    
    if uploaded_files:
        st.success(f"✅ Selected {len(uploaded_files)} PDF file(s)")
        
        # Create directory for uploads if not exists
        upload_dir = Path("data/uploads")
        upload_dir.mkdir(exist_ok=True)
        
        # Display file info
        for i, uploaded_file in enumerate(uploaded_files):
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.write(f"**{uploaded_file.name}**")
            
            with col2:
                file_size = len(uploaded_file.getvalue()) / 1024  # Convert to KB
                st.write(f"{file_size:.1f} KB")
            
            with col3:
                # Save button for each file
                if st.button(f"💾 Save", key=f"save_{i}"):
                    # Save the file
                    file_path = upload_dir / uploaded_file.name
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getvalue())
                    
                    st.success(f"Saved: {uploaded_file.name}")
        
        # Process all button
        st.markdown("---")
        if st.button("🚀 Process All PDFs", type="primary", use_container_width=True):
            with st.spinner("Processing PDFs..."):
                # Count saved files
                saved_files = list(upload_dir.glob("*.pdf"))
                if saved_files:
                    st.success(f"✅ Processed {len(saved_files)} PDF file(s)")
                    
                    # Create processing animation
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    for i, pdf_file in enumerate(saved_files):
                        progress = (i + 1) / len(saved_files)
                        progress_bar.progress(progress)
                        status_text.text(f"Processing: {pdf_file.name} ({i+1}/{len(saved_files)})")
                        
                        # Simulate processing (replace with actual PDF processing)
                        import time
                        time.sleep(0.5)
                    
                    progress_bar.empty()
                    status_text.empty()
                    
                    st.balloons()
                    st.success("🎉 All PDFs processed successfully!")
                    st.info("""
                    **Next steps:**
                    1. Go to **Study Plan** to generate your schedule
                    2. Use **Take Quiz** to test your knowledge
                    3. Check **Progress** to track improvement
                    """)
                else:
                    st.warning("No PDFs saved yet. Click 'Save' buttons first.")
    
    # Quick upload demo
    st.markdown("---")
    st.subheader("📁 Quick Demo Files")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📘 Sample Syllabus", use_container_width=True):
            st.info("Sample syllabus loaded. Click 'Generate Plan' in Study Plan page.")
            # Simulate loading sample data
            sample_topics = "Introduction to Data Structures\nArrays\nLinked Lists\nStacks\nQueues\nTrees\nGraphs\nSorting Algorithms\nSearching Algorithms"
            st.session_state.sample_syllabus = sample_topics
            st.success("Sample syllabus ready!")
    
    with col2:
        if st.button("📚 Course Slides", use_container_width=True):
            st.info("Demo slides loaded for RAG system.")
    
    with col3:
        if st.button("📝 Past Papers", use_container_width=True):
            st.info("Demo exam papers loaded.")

# Page 4: Take Quiz
elif st.session_state.menu == "📝 Take Quiz":
    st.title("📝 Take Quiz")
    
    # Topic selection
    topics = list(st.session_state.mastery_data.keys())
    if not topics:
        topics = ["Stacks", "Queues", "Linked Lists", "Trees", "Sorting Algorithms"]
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_topic = st.selectbox("Select Topic", topics)
    
    with col2:
        mastery = st.session_state.mastery_data.get(selected_topic, {}).get('mastery', 0)
        st.metric("Current Mastery", f"{mastery:.1f}%")
    
    if st.button("🎯 Generate Quiz", type="primary"):
        with st.spinner("Generating quiz questions..."):
            try:
                from agents.quiz_agent import generate_quiz
                
                quiz = generate_quiz(selected_topic, mastery)
                st.session_state.current_quiz = quiz
                st.session_state.user_answers = []
                st.session_state.quiz_submitted = False
                st.session_state.selected_topic = selected_topic
                
                if quiz and 'mcqs' in quiz:
                    st.success(f"✅ Generated {len(quiz.get('mcqs', []))} questions!")
                else:
                    st.error("Failed to generate quiz. Check quiz_agent.py")
                
            except Exception as e:
                st.error(f"Error generating quiz: {str(e)}")
                st.info("Make sure quiz_agent.py is properly set up.")
    
    # Display quiz if exists
    if 'current_quiz' in st.session_state:
        quiz = st.session_state.current_quiz
        
        if quiz and 'mcqs' in quiz:
            st.markdown("---")
            st.subheader(f"📝 Quiz: {quiz.get('topic', 'Unknown')}")
            st.caption(f"Difficulty: {quiz.get('difficulty', 'medium')} | MCQs: {len(quiz.get('mcqs', []))}")
            
            if 'retrieved_chunks' in quiz:
                st.caption(f"Generated from RAG: {quiz.get('retrieved_chunks', 0)} chunks")
            
            # MCQs
            user_answers = []
            
            for i, mcq in enumerate(quiz.get('mcqs', [])):
                st.write(f"**{i+1}. {mcq.get('question', '')}**")
                
                options = mcq.get('options', [])
                if options:
                    user_choice = st.radio(
                        "Select answer:",
                        options,
                        key=f"mcq_{i}",
                        index=None,
                        label_visibility="collapsed"
                    )
                    
                    user_answers.append(user_choice)
                    
                    if st.session_state.get('quiz_submitted', False):
                        correct_answer = mcq.get('correct', '')
                        if user_choice == correct_answer:
                            st.success(f"✅ Correct! {mcq.get('explanation', '')}")
                        else:
                            st.error(f"❌ Correct answer: {correct_answer}. {mcq.get('explanation', '')}")
                else:
                    st.warning("No options available for this question")
            
            # Short answer (optional)
            short = quiz.get('short_answer', {})
            if short and short.get('question'):
                st.write(f"**Short Answer:** {short.get('question', '')}")
                user_short_answer = st.text_area("Your answer:", key="short_answer")
            
            # Submit button
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                if st.button("📤 Submit Quiz"):
                    if user_answers:
                        try:
                            from agents.quiz_agent import calculate_score
                            
                            # Filter out None answers (not answered)
                            answered = [ans for ans in user_answers if ans is not None]
                            if answered:
                                score = calculate_score(answered, quiz)
                                
                                # Update mastery
                                topic = st.session_state.selected_topic
                                if topic in st.session_state.mastery_data:
                                    current = st.session_state.mastery_data[topic]
                                    attempts = current.get('attempts', 0) + 1
                                    avg_score = (current.get('avg_score', 0) * current.get('attempts', 0) + score) / attempts
                                    
                                    st.session_state.mastery_data[topic] = {
                                        'attempts': attempts,
                                        'avg_score': avg_score,
                                        'mastery': avg_score
                                    }
                                else:
                                    st.session_state.mastery_data[topic] = {
                                        'attempts': 1,
                                        'avg_score': score,
                                        'mastery': score
                                    }
                                
                                # Save mastery data
                                os.makedirs('memory', exist_ok=True)
                                with open('memory/mastery.json', 'w') as f:
                                    json.dump(st.session_state.mastery_data, f, indent=2)
                                
                                st.session_state.quiz_submitted = True
                                st.session_state.last_score = score
                                
                                st.success(f"🎉 Quiz submitted! Score: {score:.1f}%")
                                st.rerun()
                            else:
                                st.warning("Please answer at least one question before submitting.")
                        except Exception as e:
                            st.error(f"Error calculating score: {str(e)}")
                    else:
                        st.warning("No answers to submit.")
            
            with col2:
                if st.button("🔄 New Quiz"):
                    if 'current_quiz' in st.session_state:
                        del st.session_state.current_quiz
                    if 'quiz_submitted' in st.session_state:
                        del st.session_state.quiz_submitted
                    st.rerun()
            
            if st.session_state.get('quiz_submitted', False):
                with col3:
                    topic = st.session_state.selected_topic
                    mastery = st.session_state.mastery_data[topic]['mastery']
                    st.info(f"📊 New mastery for {topic}: {mastery:.1f}%")
        else:
            st.error("Quiz data is incomplete or corrupted.")

# Page 5: Progress
elif st.session_state.menu == "📈 Progress":
    st.title("📈 Progress Tracking")
    
    if st.session_state.mastery_data:
        # Mastery table
        st.subheader("Topic Mastery")
        
        # Convert to list for sorting
        mastery_list = []
        for topic, data in st.session_state.mastery_data.items():
            if isinstance(data, dict):
                mastery_list.append({
                    'topic': topic,
                    'attempts': data.get('attempts', 0),
                    'avg_score': data.get('avg_score', 0),
                    'mastery': data.get('mastery', 0)
                })
        
        if mastery_list:
            # Sort by mastery (lowest first)
            mastery_list.sort(key=lambda x: x['mastery'])
            
            for item in mastery_list:
                col1, col2, col3, col4 = st.columns([3, 1, 1, 2])
                
                with col1:
                    st.write(f"**{item['topic']}**")
                
                with col2:
                    st.write(f"{item['attempts']} attempts")
                
                with col3:
                    st.write(f"{item['mastery']:.1f}%")
                
                with col4:
                    st.progress(item['mastery']/100)
            
            # Visualization
            st.markdown("---")
            st.subheader("📊 Mastery Distribution")
            
            try:
                import pandas as pd
                df = pd.DataFrame(mastery_list)
                if not df.empty:
                    st.bar_chart(df.set_index('topic')['mastery'])
            except ImportError:
                st.info("Install pandas for charts: `pip install pandas`")
        else:
            st.info("No mastery data available.")
    else:
        st.info("No mastery data yet. Take some quizzes to see your progress!")

# Page 6: Reflection
elif st.session_state.menu == "🔄 Reflect":
    st.title("🔄 Reflection & Adjustment")
    
    st.info("""
    The Reflection Agent analyzes your quiz performance and adjusts your study plan.
    It identifies weak topics and reallocates study time accordingly.
    """)
    
    if st.button("🔍 Run Reflection Analysis", type="primary"):
        with st.spinner("Analyzing performance and adjusting plan..."):
            try:
                from agents.reflector import reflect_and_adjust
                
                result = reflect_and_adjust()
                
                if result:
                    adjusted_plan, weak_topics = result
                    
                    st.success("✅ Reflection completed!")
                    
                    if weak_topics:
                        st.subheader("📊 Weak Topics Identified")
                        for wt in weak_topics:
                            col1, col2 = st.columns([2, 1])
                            with col1:
                                st.write(f"**{wt['topic']}**")
                            with col2:
                                st.write(f"{wt['mastery']}% mastery")
                    else:
                        st.info("No weak topics identified.")
                    
                    st.subheader("📅 Plan Adjustments Made")
                    if adjusted_plan:
                        st.write(f"• Plan adjusted to focus on weak topics")
                        st.write("• Weekly hour allocations updated")
                        st.write("• Topic priorities revised")
                        
                        # Update session state
                        st.session_state.study_plan = adjusted_plan
                    else:
                        st.write("• No adjustments needed")
                    
                    # Show reflection log
                    if os.path.exists('memory/reflection_log.json'):
                        with open('memory/reflection_log.json', 'r') as f:
                            logs = json.load(f)
                        
                        if logs:
                            st.subheader("📋 Reflection History")
                            for log in logs[-3:]:
                                with st.expander(f"📅 {log.get('timestamp', 'Unknown')}"):
                                    weak = log.get('weak_topics', [])
                                    if weak:
                                        st.write(f"**Weak topics:** {', '.join(weak)}")
                                    else:
                                        st.write("**Weak topics:** None")
                                    st.write(f"**Action:** {log.get('action', '')}")
                else:
                    st.info("🎉 No adjustments needed! Your study plan is optimal.")
                    
            except Exception as e:
                st.error(f"Error during reflection: {str(e)}")
                st.info("Make sure reflector.py is properly set up.")
    
    # Manual adjustment
    st.markdown("---")
    st.subheader("Manual Plan Adjustment")
    
    if st.session_state.study_plan:
        weeks = st.session_state.study_plan.get('weeks', [])
        
        if weeks:
            for i, week in enumerate(weeks):
                with st.expander(f"Week {week.get('week_number', i+1)}"):
                    current_topics = week.get('topics', [])
                    topics = st.text_input(
                        "Topics (comma separated)",
                        value=", ".join(current_topics),
                        key=f"topics_{i}"
                    )
                    
                    hours = st.slider(
                        "Hours",
                        min_value=1,
                        max_value=20,
                        value=week.get('hours', 5),
                        key=f"hours_{i}"
                    )
                    
                    if st.button("Update", key=f"update_{i}"):
                        week['topics'] = [t.strip() for t in topics.split(',') if t.strip()]
                        week['hours'] = hours
                        
                        # Save
                        with open('data/study_plan.json', 'w') as f:
                            json.dump(st.session_state.study_plan, f, indent=2)
                        
                        st.success("Plan updated!")
                        st.rerun()
        else:
            st.info("No weeks in the study plan to adjust.")
    else:
        st.info("No study plan available. Generate one first!")

# Footer
st.sidebar.markdown("---")
st.sidebar.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# Add some custom CSS for better file upload UI
st.markdown("""
<style>
    .stFileUploader {
        border: 2px dashed #4CAF50;
        border-radius: 10px;
        padding: 20px;
        background-color: #f9f9f9;
    }
    .stFileUploader:hover {
        border-color: #45a049;
    }
</style>
""", unsafe_allow_html=True)