import sqlite3
from datetime import datetime

DB_NAME = "database.db"

# =================== DBni ishga tushirish va jadvallarni yaratish =================== #
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Users jadvali
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            is_blocked INTEGER DEFAULT 0
        )
    """)

    # 2. Movies jadvali
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT,
            language TEXT,
            image TEXT,
            file TEXT,
            created_at TEXT
        )
    """)
    
    # 3. Channels jadvali (Majburiy obuna Telegram kanallari)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS channels (
            channel_id TEXT PRIMARY KEY,
            invite_link TEXT
        )
    """)
    
    # 4. Social Channels jadvali (Instagram/YouTube)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS social_channels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            platform TEXT,           -- 'instagram' yoki 'youtube'
            link TEXT UNIQUE         -- Kanal linki
        )
    """)

    conn.commit()
    conn.close()

# =================== USERS FUNKSIYALARI =================== #
def add_user(user_id: int, username: str, first_name: str, last_name: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (user_id, username, first_name, last_name)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET 
            username=excluded.username,
            first_name=excluded.first_name,
            last_name=excluded.last_name
    """, (user_id, username, first_name, last_name))
    conn.commit()
    conn.close()

def block_user(user_id: int):
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("UPDATE users SET is_blocked=1 WHERE user_id=?", (user_id,))
    con.commit()
    con.close()

def unblock_user(user_id: int):
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("UPDATE users SET is_blocked=0 WHERE user_id=?", (user_id,))
    con.commit()
    con.close()
    
# =================== MOVIES FUNKSIYALARI =================== #
def add_movie(title, description, language, image=None, file=None):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO movies (title, description, language, image, file, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, language, image, file, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()

def get_movie(movie_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, language, image, file, created_at FROM movies WHERE id=?", (movie_id,))
    movie = cursor.fetchone()
    conn.close()
    return movie

def remove_movie(movie_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM movies WHERE id=?", (movie_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted

def update_movie(movie_id: int, title=None, description=None, language=None, image=None, file=None):
    movie = get_movie(movie_id)
    if not movie:
        return False
    new_title = title if title is not None else movie[1]
    new_description = description if description is not None else movie[2]
    new_language = language if language is not None else movie[3]
    new_image = image if image is not None else movie[4]
    new_file = file if file is not None else movie[5]

    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("""
        UPDATE movies
        SET title=?, description=?, language=?, image=?, file=?
        WHERE id=?
    """, (new_title, new_description, new_language, new_image, new_file, movie_id))
    con.commit()
    con.close()
    return True

def get_all_movies():
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("SELECT id, title FROM movies")
    movies = cur.fetchall()
    con.close()
    return movies

# =================== TELEGRAM CHANNELS FUNKSIYALARI =================== #
def add_channel(channel_id: str, invite_link: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO channels (channel_id, invite_link)
        VALUES (?, ?)
        ON CONFLICT(channel_id) DO UPDATE SET invite_link=excluded.invite_link
    """, (channel_id, invite_link))
    conn.commit()
    conn.close()

def remove_channel(channel_id: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM channels WHERE channel_id=?", (channel_id,))
    conn.commit()
    conn.close()

def get_channels():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT channel_id, invite_link FROM channels")
    rows = cursor.fetchall()
    conn.close()
    return rows

# =================== SOCIAL CHANNELS FUNKSIYALARI =================== #
def add_social_channel(platform: str, link: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO social_channels (platform, link)
        VALUES (?, ?)
        ON CONFLICT(link) DO NOTHING
    """, (platform, link))
    conn.commit()
    conn.close()

def get_social_channels():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, platform, link FROM social_channels") 
    rows = cursor.fetchall() 
    conn.close()
    return rows

def remove_social_channel(social_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM social_channels WHERE id=?", (social_id,))
    conn.commit()
    conn.close()

# =================== STATISTIKA FUNKSIYALARI =================== #
def get_stats():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE is_blocked=1")
    blocked_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM movies")
    total_movies = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM channels")
    total_channels = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM social_channels")
    total_social_channels = cursor.fetchone()[0]

    conn.close()

    return {
        "total_users": total_users,
        "blocked_users": blocked_users,
        "total_movies": total_movies,
        "total_channels": total_channels,
        "total_social_channels": total_social_channels
    }


def get_all_users():
    # Bu funksiya admin.py dan broadcast uchun kerak bo'lishi mumkin.
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    cur.execute("SELECT user_id FROM users WHERE is_blocked=0")
    users = [row[0] for row in cur.fetchall()]
    con.close()
    return users


if __name__ == "__main__":
    init_db()
    print("✅ Database yaratildi va barcha jadvallar tayyor!")