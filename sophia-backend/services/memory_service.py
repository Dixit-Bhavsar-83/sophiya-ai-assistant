from models import get_db_connection
from datetime import datetime
import uuid

class MemoryService:
    def __init__(self):
        self.db = get_db_connection()
    
    def save_interaction(self, conversation_id: str, user_message: str, ai_response: str):
        """Save conversation to database"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO messages (conversation_id, sender, content) VALUES (?, 'user', ?)",
            (conversation_id, user_message)
        )
        cursor.execute(
            "INSERT INTO messages (conversation_id, sender, content) VALUES (?, 'ai', ?)",
            (conversation_id, ai_response)
        )
        
        # Update conversation timestamp
        cursor.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (datetime.now(), conversation_id)
        )
        
        conn.commit()
        conn.close()
    
    def get_conversation(self, conversation_id: str):
        """Get full conversation history"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM messages 
            WHERE conversation_id = ? 
            ORDER BY timestamp ASC
        """, (conversation_id,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def store_learning(self, content: str):
        """Store learning data"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO learning_memory (content, context) VALUES (?, 'user_input')",
            (content,)
        )
        conn.commit()
        conn.close()
    
    def get_current_time(self):
        return datetime.now().isoformat()