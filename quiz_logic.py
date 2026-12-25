import json
import os

OPTIONS_PER_QUESTION = 4
TIME_LIMIT_SECONDS = 300  # 5 minutes per question
DEFAULT_QUIZ_FOLDER = "quizzes"

def main():
    quizzes = load_all_quizzes(DEFAULT_QUIZ_FOLDER)


def load_all_quizzes(folder):
    quizzes= []
    if not os.path.isdir(folder):
        return quizzes 

    for filename in sorted(os.listdir(folder)):
        if filename.endswith(".json"):
            path = os.path.join(folder, filename)
            quiz = read_json_file(path)
            if quiz is not None and is_valid_quiz(quiz):
                quizzes.append(quiz) 
    return quizzes 


def read_json_file(path):
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file) 
    except (FileNotFoundError, ValueError):
        return None


def is_valid_quiz(quiz):
    if not isinstance(quiz, dict):
        return False
    if "title" not in quiz or "questions" not in quiz:
        return False 
    if not isinstance(quiz["title"], str) or quiz["title"].strip() == "":
        return False
    if not isinstance(quiz["questions"], list) or len(quiz["questions"])== 0:
        return False

    for question in quiz["questions"]:
        if not is_valid_question(question):
            return False
    return True

def is_valid_question(question):
    if not isinstance(question, dict):
        return False 
    if "question" not in question or "options" not in question or "answer" not in question:
        return False
    if not isinstance(question["options"], list):
        return False
    if len(question["options"]) != OPTIONS_PER_QUESTION:
        return False
    if question["answer"] not in question["options"]:
        return False 
    return True


def get_quiz_titles(quizzes):
    titles = []
    for quiz in quizzes:
        titles.append(quiz["title"])
    return titles 

def find_quiz_by_title(quizzes, title):
    for quiz in quizzes:
        if quiz["title"] == title:
            return quiz
    return None 

def count_questions(quiz):
    return len(quiz["questions"])


def seconds_left(start_time, now, limit=TIME_LIMIT_SECONDS):
    remaining = limit - (now - start_time)
    if remaining < 0:
        return 0
    return int(remaining) 

def is_time_up(start_time, now, limit=TIME_LIMIT_SECONDS):
    return (now - start_time) > limit 

def format_time(seconds):
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes} min {secs:02} sec" 


def is_correct(question, chosen):
    return chosen == question["answer"]

def calculate_score(questions, answers):
    score = 0
    for i in range(len(questions)):
        if is_correct(questions[i], answers[i]):
            score +=1
    return score

def get_rating(score, total):
    if total <= 0:
        return "No score"
    percent = score / total * 100
    if percent == 100:
        return "Well done, Perfect Score -> You are a Maths Star!"
    elif percent >= 80:
        return "Excellent Score"
    elif percent >= 60:
        return "Very Good Score"
    elif percent >= 40:
        return "Good Try -> Have chances to make it better"
    else:
        return "Keep Practicing -> let's do it"

def build_review(questions, answers):
    review = []
    for i in range(len(questions)):
        question = questions[i]
        chosen = answers[i]
        explanation = question.get("explanation", "")
        review.append(
            {
                "number": i + 1,
                "question": question["question"],
                "chosen": chosen,
                "correct_answer": question["answer"],
                "is_correct": is_correct(question, chosen),
                "timed_out": chosen is None,
                "explanation": explanation,
            }
        )
    return review

if __name__ == "__main__":
    main()