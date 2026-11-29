from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__)

TOKEN = "bookworld123"


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "message": "API BookWorld opérationnelle"
    })


@app.route("/sales-by-country")
def sales_by_country():

    token = request.headers.get("Authorization")

    if token != TOKEN:
        return jsonify({
            "error": "Unauthorized"
        }), 401


    conn = sqlite3.connect("bookworld_final.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM sales_by_country
    """)

    rows = cursor.fetchall()

    conn.close()

    return jsonify(
        [dict(row) for row in rows]
    )


if __name__ == "__main__":
    app.run(debug=True)


