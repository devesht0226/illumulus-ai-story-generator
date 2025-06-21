# database.py
import sqlite3
import streamlit as st # For potential error display or logging
from datetime import datetime
DB_NAME = "sessions.db"
# No changes needed in this file
@st.cache_resource # Cache the connection across reruns for the same session
def get_db_connection():
    """Establishes and returns a database connection."""
    conn = sqlite3.connect(DB_NAME, timeout=10.0, check_same_thread=False)
    return conn

def init_db():
    """Initializes the database and creates tables if they don't exist."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            story_segment TEXT,
            feedback_type TEXT,
            rating INTEGER,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
        """)
        conn.commit()
    except sqlite3.Error as e:
        st.error(f"Database initialization error: {e}")

def create_session_in_db(session_id: str):
    """Inserts a new session into the database."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO sessions (id) VALUES (?)", (session_id,))
        conn.commit()
    except sqlite3.Error as e:
        st.error(f"Database error creating session: {e}")

def save_comprehensive_feedback(session_id: str, story_segment: str, ratings: dict, comment: str = None) -> bool:
    """Saves multiple ratings and a comment in a single transaction."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        # Save ratings
        for feedback_type, rating in ratings.items():
            c.execute("""
                INSERT INTO feedback (session_id, story_segment, feedback_type, rating, created_at) 
                VALUES (?, ?, ?, ?, ?) 
            """, (session_id, story_segment, feedback_type, rating, datetime.now()))
        
        # Save comment if provided
        if comment:
            c.execute("""
                INSERT INTO feedback (session_id, story_segment, feedback_type, comment, created_at) 
                VALUES (?, ?, ?, ?, ?) 
            """, (session_id, story_segment, "comment", comment, datetime.now()))
        
        conn.commit()
        return True
    except sqlite3.Error as e:
        conn.rollback() # Rollback changes if any error occurs
        st.error(f"Database error saving comprehensive feedback: {e}")
        return False

def save_story_feedback(session_id: str, story_segment: str, comment: str) -> bool:
    try:
        conn = get_db_connection() # Get the cached connection
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO feedback (session_id, story_segment, comment, created_at)
            VALUES (?, ?, ?, ?)
        """, (session_id, story_segment, comment, datetime.now()))
        conn.commit()
        return True
    except sqlite3.Error as e:
        st.error(f"Database error while saving feedback: {e}")
        # Log the error for more detailed debugging if needed
        print(f"SQLite error: {e}") 
        return False # The connection is managed by st.cache_resource, so don't close it here.


def count_stories() -> int:
    """Counts the total number of created sessions, representing 'stories started'."""
    conn = get_db_connection()
    c = conn.cursor()
    try:
        c.execute("SELECT COUNT(id) FROM sessions")
        count = c.fetchone()[0]
        return count if count is not None else 0
    except sqlite3.Error as e:
        st.error(f"Database error counting stories: {e}")
        return 0