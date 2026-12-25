from pathlib import Path 
from quiz_logic import calculate_score, is_valid_question, is_valid_quiz, read_json_file, get_rating


def make_question(answer="3/4"):
    return {
        "question": "What is 1/2 + 1/4?",
        "options": ["2/6", "3/4", "1/6", "2/4"],
        "answer": answer,
    }

def test_is_valid_question():
    assert is_valid_question(make_question()) is True
    assert is_valid_question(make_question(answer="not_an_option")) is False
    assert is_valid_question({"question": "Only 3", "options": ["A", "B", "C"], "answer": "A"}) is False
    assert is_valid_question({"question": "Missing options"}) is False

def test_is_valid_quiz():
    assert is_valid_quiz({"title": "Fractions", "questions": [make_question()]}) is True
    assert is_valid_quiz({"title": "Fractions", "questions": []}) is False
    assert is_valid_quiz({"title": "   ", "questions": [make_question()]}) is False
    assert is_valid_quiz({"questions": [make_question()]}) is False 


def test_calculate_score():
    q1 = make_question("3/4")
    q2 = make_question("1/2")
    questions = [q1, q2]
    assert calculate_score(questions, ["3/4", "1/2"]) == 2
    assert calculate_score(questions, ["3/4", None]) == 1
    assert calculate_score(questions, [None, "2/6"]) == 0

def test_get_rating():
    assert get_rating(0, 0) == "No score"
    assert get_rating(5, 0) == "No score"
    assert get_rating(10, 10) == "Well done, Perfect Score -> You are a Maths Star!"
    assert get_rating(9, 10) == "Excellent Score"
    assert get_rating(7, 10) == "Very Good Score"
    assert get_rating(6, 10) == "Very Good Score"
    assert get_rating(5, 10) == "Good Try -> Have chances to make it better"
    assert get_rating(4, 10) == "Good Try -> Have chances to make it better"
    assert get_rating(3, 10) == "Keep Practicing -> let's do it"
    assert get_rating(0, 10) == "Keep Practicing -> let's do it"



