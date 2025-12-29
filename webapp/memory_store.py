from db_config import get_db_connection

def save_chat_to_db(user_id, role, message):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "INSERT INTO conversation_memory (user_id, role, message) VALUES (%s, %s, %s)"
    cursor.execute(query, (user_id, role, message))
    conn.commit()
    cursor.close()
    conn.close()

def load_memory_from_db(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT role, message FROM conversation_memory WHERE user_id = %s ORDER BY timestamp"
    cursor.execute(query, (user_id,))
    history = cursor.fetchall()
    cursor.close()
    conn.close()
    return history
