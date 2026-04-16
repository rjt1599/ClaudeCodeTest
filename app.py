from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from database import get_conn, init_db

app = Flask(__name__, static_folder="static")
CORS(app)


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


# ── Exercises ──────────────────────────────────────────────

@app.route("/api/exercises")
def list_exercises():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, category FROM exercises ORDER BY category, name"
        ).fetchall()
    return jsonify([dict(r) for r in rows])


# ── Workouts ───────────────────────────────────────────────

@app.route("/api/workouts", methods=["GET"])
def list_workouts():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, date, notes FROM workouts ORDER BY date DESC"
        ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/workouts", methods=["POST"])
def create_workout():
    data = request.json
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO workouts (date, notes) VALUES (?, ?)",
            (data["date"], data.get("notes", "")),
        )
        workout_id = cur.lastrowid
    return jsonify({"id": workout_id}), 201


@app.route("/api/workouts/<int:wid>", methods=["GET"])
def get_workout(wid):
    with get_conn() as conn:
        workout = conn.execute(
            "SELECT id, date, notes FROM workouts WHERE id = ?", (wid,)
        ).fetchone()
        if not workout:
            return jsonify({"error": "Not found"}), 404
        sets = conn.execute(
            """SELECT ws.id, ws.sets, ws.reps, ws.weight_kg,
                      e.id as exercise_id, e.name as exercise_name, e.category
               FROM workout_sets ws
               JOIN exercises e ON e.id = ws.exercise_id
               WHERE ws.workout_id = ?
               ORDER BY ws.id""",
            (wid,),
        ).fetchall()
    return jsonify({**dict(workout), "sets": [dict(s) for s in sets]})


@app.route("/api/workouts/<int:wid>", methods=["DELETE"])
def delete_workout(wid):
    with get_conn() as conn:
        conn.execute("DELETE FROM workouts WHERE id = ?", (wid,))
    return "", 204


# ── Sets ───────────────────────────────────────────────────

@app.route("/api/workouts/<int:wid>/sets", methods=["POST"])
def add_set(wid):
    data = request.json
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO workout_sets (workout_id, exercise_id, sets, reps, weight_kg) VALUES (?, ?, ?, ?, ?)",
            (wid, data["exercise_id"], data["sets"], data["reps"], data["weight_kg"]),
        )
    return jsonify({"id": cur.lastrowid}), 201


@app.route("/api/sets/<int:sid>", methods=["DELETE"])
def delete_set(sid):
    with get_conn() as conn:
        conn.execute("DELETE FROM workout_sets WHERE id = ?", (sid,))
    return "", 204


# ── Progress ───────────────────────────────────────────────

@app.route("/api/progress/<int:eid>")
def progress(eid):
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT w.date, MAX(ws.weight_kg) as max_weight
               FROM workout_sets ws
               JOIN workouts w ON w.id = ws.workout_id
               WHERE ws.exercise_id = ?
               GROUP BY w.date
               ORDER BY w.date""",
            (eid,),
        ).fetchall()
    return jsonify([dict(r) for r in rows])


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
