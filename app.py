# app.py

from flask import Flask, render_template, request, redirect, url_for
from dotenv import load_dotenv
import pg8000
import os

load_dotenv()

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("PRIMARY_DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


def get_connection():
    return pg8000.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


@app.route("/")
def index():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT ContactID, FirstName, LastName, DOB
        FROM Contacts
        ORDER BY ContactID ASC
    """)

    contacts = cur.fetchall()

    cur.close()
    conn.close()

    return render_template("index.html", contacts=contacts)


@app.route("/add", methods=["POST"])
def add_contact():
    first_name = request.form.get("first_name")
    last_name = request.form.get("last_name")
    dob = request.form.get("dob")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO Contacts (FirstName, LastName, DOB)
        VALUES (%s, %s, %s)
    """, (first_name, last_name, dob))

    conn.commit()

    cur.close()
    conn.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:contact_id>", methods=["POST"])
def delete_contact(contact_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM Contacts
        WHERE ContactID = %s
    """, (contact_id,))

    conn.commit()

    cur.close()
    conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)