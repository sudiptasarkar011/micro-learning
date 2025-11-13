import sqlite3
import uuid
import bcrypt
import time
import pandas as pd
import plotly.graph_objects as go
from database import connect_db

# --- Authentication Service Component (No Changes) ---
class AuthService:
    def login(self, username, password):
        conn = connect_db()
        user = conn.execute(
            "SELECT * FROM User WHERE username = ?", (username,)
        ).fetchone()
        conn.close()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash']):
            return dict(user)
        return None

    def register(self, username, email, password):
        user_id = str(uuid.uuid4())
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        conn = connect_db()
        try:
            conn.execute(
                "INSERT INTO User (user_id, username, email, password_hash) VALUES (?, ?, ?, ?)",
                (user_id, username, email, hashed_pw)
            )
            modules = conn.execute("SELECT module_id FROM Module").fetchall()
            for mod in modules:
                conn.execute(
                    "INSERT INTO Progress (progress_id, user_id, module_id) VALUES (?, ?, ?)",
                    (str(uuid.uuid4()), user_id, mod['module_id'])
                )
            conn.commit()
            return {"user_id": user_id, "username": username}
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()

# --- Lesson & Quiz Service Component (No Changes) ---
class LessonService:
    def get_modules(self):
        conn = connect_db()
        modules = conn.execute("SELECT * FROM Module").fetchall()
        conn.close()
        return [dict(m) for m in modules]

    def get_lessons_for_module(self, module_id):
        conn = connect_db()
        lessons = conn.execute(
            "SELECT * FROM Lesson WHERE module_id = ? ORDER BY title", (module_id,)
        ).fetchall()
        conn.close()
        return [dict(l) for l in lessons]

    def get_quiz_data(self, lesson_id):
        conn = connect_db()
        quiz = conn.execute(
            "SELECT * FROM Quiz WHERE lesson_id = ? LIMIT 1", (lesson_id,)
        ).fetchone()
        
        if not quiz:
            conn.close()
            return None
            
        questions = conn.execute(
            "SELECT * FROM Question WHERE quiz_id = ?", (quiz['quiz_id'],)
        ).fetchall()
        
        quiz_data = {"quiz": dict(quiz), "questions": []}
        
        for q in questions:
            options = conn.execute(
                "SELECT * FROM Option WHERE question_id = ?", (q['question_id'],)
            ).fetchall()
            quiz_data["questions"].append({
                "question": dict(q),
                "options": [dict(o) for o in options]
            })
            
        conn.close()
        return quiz_data

# --- Progress Tracking Service Component (Corrected) ---
class ProgressService:
    def __init__(self):
        pass

    def submit_quiz_bulk(self, user_id, lesson_id, quiz_answers):
        """
        [NEW] Submits all answers at once, calculates score,
        and logs all misconceptions.
        """
        conn = connect_db()
        
        total_score = 0
        total_questions = len(quiz_answers)
        
        for question_id, selected_option_id in quiz_answers.items():
            # 1. Get the option the user selected
            option = conn.execute(
                "SELECT * FROM Option WHERE option_id = ?", (selected_option_id,)
            ).fetchone()
            
            is_correct = option['is_correct']
            score = 10 if is_correct else 0
            total_score += score
            
            # 2. Log the individual Response
            conn.execute(
                """
                INSERT INTO Response (response_id, user_id, question_id, selected_option_id, score_obtained)
                VALUES (?, ?, ?, ?, ?)
                """,
                (str(uuid.uuid4()), user_id, question_id, selected_option_id, score)
            )
            
            # 3. If incorrect, log the detailed misconception
            if not is_correct:
                # Get the correct answer's text
                correct_option = conn.execute(
                    "SELECT * FROM Option WHERE question_id = ? AND is_correct = 1", (question_id,)
                ).fetchone()
                
                conn.execute(
                    """
                    INSERT INTO Misconception_Log (log_id, user_id, question_id, misconception_label, 
                                                   user_answer_text, correct_answer_text, feedback_explanation)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(uuid.uuid4()),
                        user_id,
                        question_id,
                        option['misconception_label'],
                        option['option_text'],
                        correct_option['option_text'],
                        option['feedback_explanation']
                    )
                )

        # 4. Update the Module's overall progress
        self.update_module_progress(user_id, lesson_id, conn)
        
        conn.commit()
        conn.close()
        
        # Return the final score for this quiz
        return total_score, total_questions * 10

    def update_module_progress(self, user_id, lesson_id, conn):
        """Helper to recalculate and update a module's mastery score."""
        l = conn.execute(
            "SELECT module_id FROM Lesson WHERE lesson_id = ?", (lesson_id,)
        ).fetchone()
        module_id = l['module_id']

        all_q_ids_rows = conn.execute(
            """
            SELECT q.question_id FROM Question q
            JOIN Quiz qz ON q.quiz_id = qz.quiz_id
            JOIN Lesson l ON qz.lesson_id = l.lesson_id
            WHERE l.module_id = ?
            """, (module_id,)
        ).fetchall()
        all_q_ids = [row['question_id'] for row in all_q_ids_rows]

        scores = []
        for qid in all_q_ids:
            latest_response = conn.execute(
                """
                SELECT score_obtained FROM Response
                WHERE user_id = ? AND question_id = ?
                ORDER BY submitted_at DESC LIMIT 1
                """, (user_id, qid)
            ).fetchone()
            if latest_response:
                scores.append(latest_response['score_obtained'])
        
        total_questions = len(all_q_ids)
        total_score = sum(scores)
        mastery_score = (total_score / (total_questions * 10)) * 100 if total_questions > 0 else 0
        
        conn.execute(
            """
            UPDATE Progress SET mastery_score = ?, last_activity_at = CURRENT_TIMESTAMP
            WHERE user_id = ? AND module_id = ?
            """,
            (mastery_score, user_id, module_id)
        )

# --- Dashboard & Recommendation Service (Corrected) ---
class DashboardService:
    def get_progress_gauges(self, user_id):
        conn = connect_db()
        progress_data = conn.execute(
            """
            SELECT m.title, p.mastery_score FROM Progress p
            JOIN Module m ON p.module_id = m.module_id
            WHERE p.user_id = ?
            """, (user_id,)
        ).fetchall()
        conn.close()
        
        figures = []
        for row in progress_data:
            score = row['mastery_score']
            title = row['title'].split(":")[0]
            color = "#2ecc71" if score >= 80 else "#f1c40f" if score >= 50 else "#e74c3c"
            
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = score,
                title = {'text': title, 'font': {'size': 14}},
                number = {'suffix': "%", 'font': {'size': 20}},
                gauge = {
                    'axis': {'range': [None, 100], 'visible': False},
                    'bar': {'color': color, 'thickness': 1},
                    'steps': [{'range': [0, 100], 'color': "#ecf0f1"}]
                }
            ))
            fig.update_layout(height=200, margin={'t':40,'b':10,'l':10,'r':10})
            figures.append(fig)
        
        return figures

    def get_misconception_analysis(self, user_id):
        """ 
        [NEW] Gets all data for the detailed AI analysis dropdowns.
        Groups all incorrect answers by their misconception label.
        """
        conn = connect_db()
        query = """
        SELECT 
            ml.misconception_label,
            q.question_text,
            ml.user_answer_text,
            ml.correct_answer_text,
            ml.feedback_explanation
        FROM Misconception_Log ml
        JOIN Question q ON ml.question_id = q.question_id
        WHERE ml.user_id = ?
        ORDER BY ml.detected_at DESC
        """
        rows = conn.execute(query, (user_id,)).fetchall()
        conn.close()
        
        # Group the results by misconception label
        analysis_data = {}
        for row in rows:
            label = row['misconception_label']
            if label not in analysis_data:
                analysis_data[label] = []
            
            analysis_data[label].append({
                "question": row['question_text'],
                "user_answer": row['user_answer_text'],
                "correct_answer": row['correct_answer_text'],
                "explanation": row['feedback_explanation']
            })
            
        return analysis_data