import sqlite3
from datetime import datetime
from settings import DB_FILENAME
from logger_setup import get_logger

logger = get_logger("db")


def init_db():
    """
    Garante que a tabela exista com UNIQUE(player, difficulty)
    permitindo que a mesma pessoa tenha rankings diferentes
    por dificuldade.
    """
    try:
        conn = sqlite3.connect(DB_FILENAME)
        c = conn.cursor()

        c.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name='scores';
        """)
        exists = c.fetchone()

        if not exists:
            c.execute('''
                CREATE TABLE scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    difficulty TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(player, difficulty)
                )
            ''')
            conn.commit()
            conn.close()
            return
        
        c.execute("PRAGMA table_info(scores)")
        cols = [col[1] for col in c.fetchall()]

        if "difficulty" in cols:
            c.execute('''
                CREATE TABLE IF NOT EXISTS scores_new (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    difficulty TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(player, difficulty)
                )
            ''')

            try:
                c.execute("""
                    INSERT OR IGNORE INTO scores_new (player, score, difficulty, created_at)
                    SELECT player, score, difficulty, created_at FROM scores
                """)
            except Exception:
                c.execute("""
                    INSERT OR IGNORE INTO scores_new (player, score, difficulty, created_at)
                    SELECT player, score, 'normal', created_at FROM scores
                """)

            c.execute("DROP TABLE scores")
            c.execute("ALTER TABLE scores_new RENAME TO scores")
            conn.commit()

        conn.close()

    except Exception as e:
        logger.exception("Erro inicializando o banco de dados: %s", e)
        raise


def save_score(player_name: str, score: int, difficulty: str):
    """
    Salva recorde levando em conta (player + difficulty).
    Se já houver um recorde para essa combinação, só atualiza
    se o score for maior.
    """
    try:
        conn = sqlite3.connect(DB_FILENAME)
        c = conn.cursor()

        now = datetime.now().isoformat()

        c.execute("""
            SELECT score FROM scores
            WHERE player = ? AND difficulty = ?
        """, (player_name, difficulty))

        row = c.fetchone()

        if row:
            existing_score = int(row[0])

            if score > existing_score:
                c.execute("""
                    UPDATE scores
                    SET score = ?, created_at = ?
                    WHERE player = ? AND difficulty = ?
                """, (score, now, player_name, difficulty))
        else:
            c.execute("""
                INSERT INTO scores (player, score, difficulty, created_at)
                VALUES (?, ?, ?, ?)
            """, (player_name, score, difficulty, now))

        conn.commit()
        conn.close()

    except Exception as e:
        logger.exception("Erro ao salvar score: %s", e)
        raise


def get_top_scores(limit=10):
    """
    Ranking ordenado por pontuação (desc),
    sem misturar dificuldades.
    """
    try:
        conn = sqlite3.connect(DB_FILENAME)
        c = conn.cursor()

        c.execute("""
            SELECT player, score, difficulty, created_at
            FROM scores
            ORDER BY score DESC
            LIMIT ?
        """, (limit,))

        rows = c.fetchall()
        conn.close()
        return rows

    except Exception as e:
        logger.exception("Erro ao buscar ranking: %s", e)
        raise
