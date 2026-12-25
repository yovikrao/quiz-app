import time
import streamlit as st

import quiz_logic as ql
QUIZ_FOLDER = "quizzes"


def main():
    setup_page()
    init_session_state() 
    quizzes = ql.load_all_quizzes(QUIZ_FOLDER)

    if st.session_state["screen"] == "start":
        show_start_screen(quizzes)
    elif st.session_state["screen"] == "quiz":
        show_quiz_screen()
    elif st.session_state["screen"] == "result":
        show_result_screen()

def setup_page():
    st.set_page_config(page_title ="Maths Quiz", page_icon = "🧮")
    st.title("Maths Quiz")


def init_session_state():
    defaults = {
        "screen": "start",
        "student_name": "",
        "quiz": None,
        "current_index": 0,
        "answers": [],
        "question_start_time": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def show_start_screen(quizzes):
    st.subheader("Welcome!")

    if len(quizzes) == 0:
        st.error("No quizzes found. Please add quiz files to the quizzes folder.")
        return

    name = st.text_input("Enter your name",value=st.session_state["student_name"])
    titles = ql.get_quiz_titles(quizzes)
    title = st.selectbox("Choose a quiz", titles)
    quiz = ql.find_quiz_by_title(quizzes, title)

    if quiz is None:
        st.error("Quiz not found.")
        return

    if "description" in quiz:
        st.caption(quiz["description"])
    st.write(
        f"This quiz has {ql.count_questions(quiz)} questions. "
        "You will get 5 minutes for each question. Click on options to check the time (it will not refresh continuously without clicks)"
    )

    if st.button("Start Quiz"):
        if name.strip() == "":
            st.warning("Please enter your name first.")
        else:
            start_quiz(name.strip(),quiz)


def start_quiz(name, quiz):
    st.session_state["student_name"] = name
    st.session_state["quiz"] = quiz
    st.session_state["current_index"] = 0
    st.session_state["answers"] = []
    st.session_state["question_start_time"]= time.time()	
    st.session_state["screen"] = "quiz"
    st.rerun()

def show_quiz_screen():
    quiz = st.session_state["quiz"]
    index = st.session_state["current_index"]
    question = quiz["questions"][index]
    total = ql.count_questions(quiz)
    start = st.session_state["question_start_time"]
    now = time.time()

    st.subheader(quiz["title"])
    st.write(f"Student: {st.session_state['student_name']}")
    st.progress(index / total)
    st.markdown(f"**Question {index + 1} of {total}**")
    st.write(question["question"])

    button_label = "Finish" if index == total - 1 else "Next"

    if ql.is_time_up(start, now):
        st.error("Time's up for this question!")
        if st.button(button_label):
            save_answer_and_move_on(None)
        return

    st.info(f"Time left: {ql.format_time(ql.seconds_left(start, now))}")

    choice = st.radio(
        "Pick one answer:",
        question["options"],
        index=None,
        key=f"choice_{index}", 
    )

    if st.button(button_label):
        if choice is None:
            st.warning("Please choose an answer first.")
        else:
            save_answer_and_move_on(choice)


def save_answer_and_move_on(choice):
    if ql.is_time_up(st.session_state["question_start_time"], time.time()):
        choice = None

    st.session_state["answers"].append(choice)

    total = ql.count_questions(st.session_state["quiz"])
    if st.session_state["current_index"] == total - 1:
        st.session_state["screen"]= "result"
    else:
        st.session_state["current_index"] +=1
        st.session_state["question_start_time"] = time.time()

    st.rerun() 


def show_result_screen():
    quiz = st.session_state["quiz"]
    questions = quiz["questions"]
    answers = st.session_state["answers"]
    name = st.session_state["student_name"]

    score = ql.calculate_score(questions, answers)
    total = ql.count_questions(quiz)
    rating = ql.get_rating(score, total)

    st.subheader(f"Well done, {name}!")
    st.success(f"You scored {score} out of {total} in {quiz['title']}")
    st.markdown(f"### Your rating: {rating}")
    st.progress(score / total if total > 0 else 0)

    if score == total and total > 0:
        st.balloons() 

    review = ql.build_review(questions,answers)
    show_answer_review(review)

    if st.button("Try another quiz"):
        restart_app()

def show_answer_review(review):
    st.subheader("Answer page")

    for item in review:
        if item["timed_out"]:
            icon = "Time out"
            your_answer = "No answer (time over)"
        elif item["is_correct"]:
            icon = "Correct"
            your_answer = item["chosen"]
        else:
            icon = "Incorrect"
            your_answer = item["chosen"]

        st.markdown(f"**[{icon}] Q{item['number']}. {item['question']}**")
        st.write(f"Your answer: {your_answer}")
        if not item["is_correct"]:
            st.write(f"Correct answer : {item['correct_answer']}")
        if item["explanation"] != "":
            st.caption(item["explanation"])
        st.divider() 


def restart_app():
    st.session_state["screen"] ="start"
    st.session_state["quiz"] = None
    st.session_state["current_index"] = 0
    st.session_state["answers"] = []
    st.session_state["question_start_time"] = 0
    st.rerun()	



if __name__ == "__main__":
    main()