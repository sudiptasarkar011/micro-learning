import sqlite3

DB_NAME = 'finance_mentor.db'

def connect_db():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # Allows accessing columns by name
    return conn

def create_tables():
    """Creates all tables as defined in the ERD."""
    conn = connect_db()
    cursor = conn.cursor()
    
    # --- Drop existing tables for a clean rebuild ---
    tables_to_drop = [
        'Recommendation', 'Resource', 'Progress', 'Response_Misconception', 
        'Response', 'Misconception', 'Misconception_Log', 'Option', 'Question', 
        'Quiz', 'Lesson', 'Module', 'User'
    ]
    for table in tables_to_drop:
        cursor.execute(f"DROP TABLE IF EXISTS {table};")

    # --- Rebuilt Tables ---
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS User (
        user_id TEXT PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Module (
        module_id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        description TEXT
    );""")
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Lesson (
        lesson_id TEXT PRIMARY KEY,
        module_id TEXT NOT NULL,
        title TEXT NOT NULL,
        difficulty TEXT,
        FOREIGN KEY (module_id) REFERENCES Module (module_id)
    );""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Quiz (
        quiz_id TEXT PRIMARY KEY,
        lesson_id TEXT,
        title TEXT NOT NULL,
        FOREIGN KEY (lesson_id) REFERENCES Lesson (lesson_id)
    );""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Question (
        question_id TEXT PRIMARY KEY,
        quiz_id TEXT NOT NULL,
        question_text TEXT NOT NULL,
        FOREIGN KEY (quiz_id) REFERENCES Quiz (quiz_id)
    );""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Option (
        option_id TEXT PRIMARY KEY,
        question_id TEXT NOT NULL,
        option_text TEXT NOT NULL,
        is_correct BOOLEAN NOT NULL,
        misconception_label TEXT,
        feedback_explanation TEXT,
        FOREIGN KEY (question_id) REFERENCES Question (question_id)
    );""")

    # [MODIFIED] This table is now the core of the AI Analysis
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Misconception_Log (
        log_id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        question_id TEXT NOT NULL,
        misconception_label TEXT,
        user_answer_text TEXT,
        correct_answer_text TEXT,
        feedback_explanation TEXT,
        detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES User (user_id),
        FOREIGN KEY (question_id) REFERENCES Question (question_id)
    );""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Progress (
        progress_id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        module_id TEXT NOT NULL,
        mastery_score REAL DEFAULT 0.0,
        last_activity_at TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES User (user_id),
        FOREIGN KEY (module_id) REFERENCES Module (module_id)
    );""")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Response (
        response_id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        question_id TEXT NOT NULL,
        submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        selected_option_id TEXT,
        score_obtained INTEGER,
        FOREIGN KEY (user_id) REFERENCES User (user_id),
        FOREIGN KEY (question_id) REFERENCES Question (question_id),
        FOREIGN KEY (selected_option_id) REFERENCES Option (option_id)
    );""")
    
    conn.commit()
    conn.close()
    print("Database tables created successfully (Submission Schema).")

if __name__ == "__main__":
    create_tables()