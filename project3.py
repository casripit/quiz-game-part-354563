#!/usr/bin/env python3
"""
Quiz Game (Multiple Choice)
Load questions from JSON, shuffle them, run timed quiz,
track score, and show leaderboard.
"""

import json
import random
import time
import os
from datetime import datetime
from typing import List, Dict, Optional

QUESTIONS_FILE = "quiz_questions.json"
LEADERBOARD_FILE = "quiz_leaderboard.json"
DEFAULT_TIME_LIMIT = 30  # seconds per question

def create_sample_questions() -> None:
    """Create sample questions file if it doesn't exist."""
    if os.path.exists(QUESTIONS_FILE):
        return
    
    sample_questions = [
        {
            "question": "What is the capital of France?",
            "options": ["London", "Berlin", "Paris", "Madrid"],
            "correct": 2,
            "difficulty": "easy"
        },
        {
            "question": "Which planet is known as the Red Planet?",
            "options": ["Venus", "Mars", "Jupiter", "Saturn"],
            "correct": 1,
            "difficulty": "easy"
        },
        {
            "question": "What is 2 + 2 * 2?",
            "options": ["8", "6", "4", "10"],
            "correct": 1,
            "difficulty": "medium"
        },
        {
            "question": "Who painted the Mona Lisa?",
            "options": ["Van Gogh", "Picasso", "Da Vinci", "Rembrandt"],
            "correct": 2,
            "difficulty": "easy"
        },
        {
            "question": "What is the largest ocean on Earth?",
            "options": ["Atlantic", "Indian", "Arctic", "Pacific"],
            "correct": 3,
            "difficulty": "easy"
        },
        {
            "question": "In which year did World War II end?",
            "options": ["1943", "1944", "1945", "1946"],
            "correct": 2,
            "difficulty": "medium"
        },
        {
            "question": "What is the chemical symbol for gold?",
            "options": ["Go", "Gd", "Au", "Ag"],
            "correct": 2,
            "difficulty": "medium"
        },
        {
            "question": "Which programming language is known as the 'language of the web'?",
            "options": ["Python", "JavaScript", "Java", "C++"],
            "correct": 1,
            "difficulty": "easy"
        },
        {
            "question": "What is the speed of light in vacuum?",
            "options": ["299,792,458 m/s", "150,000,000 m/s", "500,000,000 m/s", "1,000,000,000 m/s"],
            "correct": 0,
            "difficulty": "hard"
        },
        {
            "question": "Who wrote 'Romeo and Juliet'?",
            "options": ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"],
            "correct": 1,
            "difficulty": "easy"
        }
    ]
    
    with open(QUESTIONS_FILE, 'w') as f:
        json.dump(sample_questions, f, indent=2)
    print(f"Created sample questions file: {QUESTIONS_FILE}")

def load_questions(difficulty: Optional[str] = None) -> List[Dict]:
    """Load questions from JSON file."""
    create_sample_questions()
    
    try:
        with open(QUESTIONS_FILE, 'r') as f:
            questions = json.load(f)
        
        if difficulty and difficulty != "all":
            questions = [q for q in questions if q.get("difficulty", "medium") == difficulty]
        
        return questions
    except (json.JSONDecodeError, IOError):
        print("Error loading questions!")
        return []

def load_leaderboard() -> List[Dict]:
    """Load leaderboard from JSON file."""
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    
    try:
        with open(LEADERBOARD_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def save_leaderboard(leaderboard: List[Dict]) -> None:
    """Save leaderboard to JSON file."""
    with open(LEADERBOARD_FILE, 'w') as f:
        json.dump(leaderboard, f, indent=2)

def add_to_leaderboard(name: str, score: int, total_questions: int, time_taken: float) -> None:
    """Add score to leaderboard."""
    leaderboard = load_leaderboard()
    
    entry = {
        "name": name,
        "score": score,
        "total_questions": total_questions,
        "percentage": round((score / total_questions) * 100, 1),
        "time_taken": round(time_taken, 1),
        "date": datetime.now().isoformat()
    }
    
    leaderboard.append(entry)
    
    # Sort by score (descending), then by time (ascending)
    leaderboard.sort(key=lambda x: (-x["score"], x["time_taken"]))
    
    # Keep only top 10
    leaderboard = leaderboard[:10]
    
    save_leaderboard(leaderboard)

def display_leaderboard() -> None:
    """Display the leaderboard."""
    leaderboard = load_leaderboard()
    
    print("\n" + "=" * 60)
    print("LEADERBOARD")
    print("=" * 60)
    
    if not leaderboard:
        print("No scores yet. Be the first to play!")
        return
    
    print(f"{'Rank':<5} {'Name':<15} {'Score':<8} {'%':<6} {'Time':<8} {'Date':<12}")
    print("-" * 60)
    
    for i, entry in enumerate(leaderboard, 1):
        date = entry["date"][:10]  # Just the date part
        print(f"{i:<5} {entry['name']:<15} {entry['score']:<8} {entry['percentage']:<6}% "
              f"{entry['time_taken']:<8}s {date:<12}")

def run_quiz(name: str, num_questions: int = 10, difficulty: str = "all", time_limit: int = DEFAULT_TIME_LIMIT) -> None:
    """Run the quiz game."""
    questions = load_questions(difficulty)
    
    if not questions:
        print("No questions available!")
        return
    
    if len(questions) < num_questions:
        num_questions = len(questions)
        print(f"Only {num_questions} questions available.")
    
    # Shuffle and select questions
    random.shuffle(questions)
    quiz_questions = questions[:num_questions]
    
    print(f"\nStarting quiz for {name}!")
    print(f"{num_questions} questions, {time_limit} seconds per question")
    print("Press Enter to start...")
    input()
    
    score = 0
    start_time = time.time()
    
    for i, q in enumerate(quiz_questions, 1):
        print(f"\nQuestion {i}/{num_questions}")
        print(f"Difficulty: {q.get('difficulty', 'unknown').upper()}")
        print(f"\n{q['question']}")
        
        # Shuffle options but keep track of correct answer
        options = q['options'].copy()
        correct_index = q['correct']
        correct_answer = options[correct_index]
        
        # Create shuffled list with indices
        indexed_options = list(enumerate(options))
        random.shuffle(indexed_options)
        
        # Display shuffled options
        for idx, option in indexed_options:
            print(f"  {chr(65 + idx)}. {option}")
        
        # Find the new index of correct answer
        new_correct_idx = next(idx for idx, option in indexed_options if option == correct_answer)
        
        # Timer for this question
        question_start = time.time()
        print(f"\nTime remaining: {time_limit}s", end="")
        
        answer = ""
        while time.time() - question_start < time_limit:
            remaining = int(time_limit - (time.time() - question_start))
            print(f"\rTime remaining: {remaining}s ", end="", flush=True)
            
            # Non-blocking input check (simplified version)
            import select
            import sys
            
            if select.select([sys.stdin], [], [], 0.1)[0]:
                answer = sys.stdin.readline().strip().upper()
                break
        
        print()  # New line after timer
        
        if not answer:
            print("Time's up!")
            correct_letter = chr(65 + new_correct_idx)
            print(f"Correct answer: {correct_letter}. {correct_answer}")
        elif answer in ['A', 'B', 'C', 'D']:
            answer_idx = ord(answer) - 65
            if answer_idx == new_correct_idx:
                print("Correct! +1 point")
                score += 1
            else:
                correct_letter = chr(65 + new_correct_idx)
                print(f"Wrong! Correct answer: {correct_letter}. {correct_answer}")
        else:
            print("Invalid answer!")
            correct_letter = chr(65 + new_correct_idx)
            print(f"Correct answer: {correct_letter}. {correct_answer}")
    
    total_time = time.time() - start_time
    
    print("\n" + "=" * 40)
    print("QUIZ COMPLETE!")
    print("=" * 40)
    print(f"Your score: {score}/{num_questions}")
    print(f"Percentage: {round((score/num_questions) * 100, 1)}%")
    print(f"Time taken: {round(total_time, 1)} seconds")
    
    # Add to leaderboard
    add_to_leaderboard(name, score, num_questions, total_time)
    
    print("\nScore saved to leaderboard!")

def main_menu() -> None:
    """Main menu for the quiz game."""
    while True:
        print("\n" + "=" * 40)
        print("QUIZ GAME")
        print("=" * 40)
        print("1. Start Quiz")
        print("2. View Leaderboard")
        print("3. Exit")
        
        choice = input("\nSelect option (1-3): ").strip()
        
        if choice == '1':
            # Get player name
            name = input("Enter your name: ").strip()
            if not name:
                name = "Anonymous"
            
            # Get difficulty
            print("\nDifficulty levels:")
            print("1. Easy")
            print("2. Medium") 
            print("3. Hard")
            print("4. All")
            
            diff_choice = input("Select difficulty (1-4): ").strip()
            difficulty_map = {"1": "easy", "2": "medium", "3": "hard", "4": "all"}
            difficulty = difficulty_map.get(diff_choice, "all")
            
            # Get number of questions
            try:
                num_q = int(input("Number of questions (1-20) [default: 10]: ") or "10")
                num_q = max(1, min(20, num_q))
            except ValueError:
                num_q = 10
            
            # Get time limit
            try:
                time_limit = int(input("Time per question (seconds) [default: 30]: ") or "30")
                time_limit = max(5, min(120, time_limit))
            except ValueError:
                time_limit = 30
            
            run_quiz(name, num_q, difficulty, time_limit)
            
        elif choice == '2':
            display_leaderboard()
            
        elif choice == '3':
            print("Goodbye!")
            break
            
        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    main_menu()
