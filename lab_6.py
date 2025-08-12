import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import random

# Set page configuration
st.set_page_config(page_title="EduPlatform", layout="wide", page_icon="📚")

# Sample data for courses
courses_data = {
    "Course ID": [1, 2, 3, 4, 5],
    "Title": ["Python Programming", "Data Science Basics", "Web Development", "Machine Learning", "Cloud Computing"],
    "Category": ["Programming", "Data Science", "Web Development", "Data Science", "Cloud"],
    "Duration (hours)": [20, 15, 25, 30, 18],
    "Progress (%)": [0, 0, 0, 0, 0],
    "Rating": [4.8, 4.5, 4.7, 4.9, 4.3]
}
df_courses = pd.DataFrame(courses_data)

# Sample quiz data
quiz_data = {
    "Python Programming": [
        {"question": "What is the output of print(2 ** 3)?", "options": ["6", "8", "9", "12"], "answer": "8"},
        {"question": "Which keyword defines a function in Python?", "options": ["func", "def", "function", "lambda"], "answer": "def"}
    ],
    "Data Science Basics": [
        {"question": "What is Pandas primarily used for?", "options": ["Web scraping", "Data analysis", "Machine learning", "Networking"], "answer": "Data analysis"}
    ]
}

# Initialize user database (in-memory for simplicity)
if 'users' not in st.session_state:
    st.session_state.users = {}  # Format: {username: {"password": str, "progress": dict, "enrolled_courses": list}}

# Login/Signup Page
def auth_page():
    st.title("EduPlatform Login")
    auth_choice = st.sidebar.radio("Choose Action", ["Login", "Signup"])

    if auth_choice == "Signup":
        st.subheader("Create a New Account")
        new_username = st.text_input("Username")
        new_password = st.text_input("Password", type="password")
        if st.button("Signup"):
            if new_username in st.session_state.users:
                st.error("Username already exists!")
            elif new_username and new_password:
                st.session_state.users[new_username] = {
                    "password": new_password,
                    "progress": df_courses["Progress (%)"].to_dict(),
                    "enrolled_courses": []
                }
                st.success("Account created! Please login.")
            else:
                st.error("Please fill in all fields.")

    else:
        st.subheader("Login to Your Account")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            if username in st.session_state.users and st.session_state.users[username]["password"] == password:
                st.session_state.current_user = username
                st.success("Logged in successfully!")
            else:
                st.error("Invalid username or password.")

# Main app logic
if 'current_user' not in st.session_state:
    auth_page()
else:
    # Sidebar for navigation
    st.sidebar.title(f"EduPlatform Navigation - {st.session_state.current_user}")
    page = st.sidebar.radio("Go to", ["Dashboard", "Courses", "Quiz"])
    if st.sidebar.button("Logout"):
        del st.session_state.current_user
        st.rerun()

    # Get user-specific data
    user_data = st.session_state.users[st.session_state.current_user]
    
    # Dashboard Page
    if page == "Dashboard":
        st.title(f"📚 Welcome to EduPlatform, {st.session_state.current_user}")
        st.markdown("Your personalized e-learning dashboard with progress tracking and insights.")

        # Enrollment section
        st.subheader("Enroll in a Course")
        course_to_enroll = st.selectbox("Select a course to enroll", df_courses["Title"].tolist())
        if st.button("Enroll Now"):
            if course_to_enroll not in user_data["enrolled_courses"]:
                user_data["enrolled_courses"].append(course_to_enroll)
                st.success(f"Enrolled in {course_to_enroll}!")

        # Progress visualization
        if user_data["enrolled_courses"]:
            st.subheader("Your Learning Progress")
            enrolled_df = df_courses[df_courses["Title"].isin(user_data["enrolled_courses"])].copy()
            enrolled_df["Progress (%)"] = [user_data["progress"].get(i, 0) for i in enrolled_df.index]
            
            # Bar chart for progress
            fig = px.bar(enrolled_df, x="Title", y="Progress (%)", 
                        title="Course Progress", color="Title",
                        labels={"Progress (%)": "Completion (%)"},
                        height=400)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

            # Pie chart for course categories
            category_counts = enrolled_df["Category"].value_counts().reset_index()
            category_counts.columns = ["Category", "Count"]
            fig_pie = px.pie(category_counts, values="Count", names="Category", 
                            title="Enrolled Courses by Category", height=400)
            st.plotly_chart(fig_pie, use_container_width=True)

        else:
            st.info("Enroll in a course to see your progress!")

    # Courses Page
    elif page == "Courses":
        st.title("📖 Available Courses")
        st.markdown("Browse and manage your courses below.")

        # Filter courses by category
        category_filter = st.selectbox("Filter by Category", ["All"] + list(df_courses["Category"].unique()))
        filtered_courses = df_courses if category_filter == "All" else df_courses[df_courses["Category"] == category_filter]

        # Display courses in a grid
        cols = st.columns(3)
        for idx, row in filtered_courses.iterrows():
            with cols[idx % 3]:
                st.markdown(f"**{row['Title']}**")
                st.write(f"Category: {row['Category']}")
                st.write(f"Duration: {row['Duration (hours)']} hours")
                st.write(f"Rating: {row['Rating']} ⭐")
                if row["Title"] in user_data["enrolled_courses"]:
                    progress = user_data["progress"].get(row["Course ID"] - 1, 0)
                    new_progress = st.slider(f"Update progress for {row['Title']}", 0, 100, progress)
                    if new_progress != progress:
                        user_data["progress"][row["Course ID"] - 1] = new_progress
                        st.success(f"Progress updated to {new_progress}%")
                else:
                    if st.button(f"Enroll in {row['Title']}", key=f"enroll_{row['Course ID']}"):
                        user_data["enrolled_courses"].append(row["Title"])
                        st.success(f"Enrolled in {row['Title']}!")

    # Quiz Page
    elif page == "Quiz":
        st.title("🧠 Take a Quiz")
        st.markdown("Test your knowledge with course-specific quizzes.")

        if user_data["enrolled_courses"]:
            selected_course = st.selectbox("Select a Course for Quiz", user_data["enrolled_courses"])
            if selected_course in quiz_data:
                st.subheader(f"Quiz: {selected_course}")
                quiz = quiz_data[selected_course]
                total_questions = len(quiz)

                # Initialize session state for quiz score and answers
                if f"quiz_score_{selected_course}" not in st.session_state:
                    st.session_state[f"quiz_score_{selected_course}"] = 0
                if f"answered_questions_{selected_course}" not in st.session_state:
                    st.session_state[f"answered_questions_{selected_course}"] = set()

                for i, q in enumerate(quiz):
                    st.markdown(f"**Question {i+1}: {q['question']}**")
                    answer = st.radio(f"Select an answer for question {i+1}", q["options"], key=f"q_{i}_{selected_course}")
                    if st.button(f"Submit Answer {i+1}", key=f"submit_{i}_{selected_course}"):
                        if i not in st.session_state[f"answered_questions_{selected_course}"]:
                            if answer == q["answer"]:
                                st.session_state[f"quiz_score_{selected_course}"] += 1
                                st.success("Correct!")
                            else:
                                st.error(f"Incorrect. The correct answer is {q['answer']}.")
                            st.session_state[f"answered_questions_{selected_course}"].add(i)
                
                if st.button("Show Results", key=f"show_results_{selected_course}"):
                    score = st.session_state[f"quiz_score_{selected_course}"]
                    st.markdown(f"**Your Score: {score}/{total_questions}**")
                    # Radar chart for quiz performance
                    fig_radar = go.Figure(data=go.Scatterpolar(
                        r=[score/total_questions*100, 100-score/total_questions*100],
                        theta=['Correct', 'Incorrect'],
                        fill='toself'
                    ))
                    fig_radar.update_layout(
                        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                        showlegend=False, title="Quiz Performance"
                    )
                    st.plotly_chart(fig_radar, use_container_width=True)
                    # Reset score and answered questions after showing results
                    st.session_state[f"quiz_score_{selected_course}"] = 0
                    st.session_state[f"answered_questions_{selected_course}"] = set()
            else:
                st.warning("No quiz available for this course yet.")
        else:
            st.info("Enroll in a course to take a quiz!")

    # Footer
    st.markdown("---")
    st.markdown("EduPlatform © 2025 | Built with Streamlit")