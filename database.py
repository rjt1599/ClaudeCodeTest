import sqlite3

DB = "workout.db"

EXERCISES = [
    ("Bench Press", "Chest"),
    ("Incline Bench Press", "Chest"),
    ("Push-Up", "Chest"),
    ("Squat", "Legs"),
    ("Leg Press", "Legs"),
    ("Lunges", "Legs"),
    ("Deadlift", "Back"),
    ("Pull-Up", "Back"),
    ("Bent-Over Row", "Back"),
    ("Lat Pulldown", "Back"),
    ("Overhead Press", "Shoulders"),
    ("Lateral Raise", "Shoulders"),
    ("Bicep Curl", "Arms"),
    ("Tricep Dip", "Arms"),
    ("Skull Crusher", "Arms"),
    ("Plank", "Core"),
    ("Crunch", "Core"),
    ("Russian Twist", "Core"),
    ("Running", "Cardio"),
    ("Cycling", "Cardio"),
    ("Jump Rope", "Cardio"),
]


def get_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS exercises (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT NOT NULL,
                category TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS workouts (
                id    INTEGER PRIMARY KEY AUTOINCREMENT,
                date  TEXT NOT NULL,
                notes TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS workout_sets (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                workout_id  INTEGER NOT NULL REFERENCES workouts(id) ON DELETE CASCADE,
                exercise_id INTEGER NOT NULL REFERENCES exercises(id),
                sets        INTEGER NOT NULL,
                reps        INTEGER NOT NULL,
                weight_kg   REAL NOT NULL
            );
        """)
        if conn.execute("SELECT COUNT(*) FROM exercises").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO exercises (name, category) VALUES (?, ?)", EXERCISES
            )
