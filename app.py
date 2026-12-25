# app.py

from flask import Flask, render_template, request, redirect, url_for, session
from dotenv import load_dotenv
import pg8000
import os

load_dotenv()

app = Flask(__name__)
# Required for session to work; load this from your .env file in production
app.secret_key = os.environ.get("SECRET_KEY", "dev-fallback-key")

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

# [1] user add non-standard item
# (this function modifies the database, do standard connection and cursor open and close)
# user input: item name
# check if logged in user exists, if not, do nothing (print some message)
# - check if session["user_id"] is a positive number
# add the user_id and the item_name to the items db
# handle db errors
# return
def add_custom_item(item_name):
    if not (session.get("user_id") and session.get("user_id") > 0):
        print("No user logged in, cannot add custom user item!")
        return

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO items (user_id, item_name) 
            VALUES (%s, %s)
        """, (session["user_id"], item_name))
        conn.commit()
    except Exception as e:
        print(f"Error in register_user: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

# [2] user add non-standard unit
# (this function modifies the database, do standard connection and cursor open and close)
# user input: unit name
# check if logged in user exists, if not, do nothing (print some message)
# - check if session["user_id"] is a positive number
# add the user_id and the unit_name to the items db
# handle db errors
# return
def add_custom_unit(unit_name):
    if not (session.get("user_id") and session.get("user_id") > 0):
        print("No user logged in, cannot add custom user unit!")
        return

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO units (user_id, unit_name) 
            VALUES (%s, %s)
        """, (session["user_id"], unit_name))
        conn.commit()
    except Exception as e:
        print(f"Error in register_user: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

def add_pivot_items_units(item_ref, unit_ref):
    if not (session.get("user_id") and session.get("user_id") > 0):
        print("No user logged in, cannot add custom user item!")
        return

    conn = get_connection()
    cur = conn.cursor()

    # get the user id for "everyone"
    try:
        cur.execute("""
            SELECT id 
            FROM users 
            WHERE username = 'everyone';
        """)
        everyone_user_id = int(cur.fetchone()[0])
    except Exception as e:
            print(f"Error in remove_user: {e}")
            conn.rollback()

    # make sure item_ref is in the items
    try:
        cur.execute("""
            SELECT id 
            FROM items 
            WHERE ( user_id = %s )
            or ( user_id = %s )
        """, (session["user_id"], everyone_user_id))
        valid_item_ids = cur.fetchall()
        if item_ref not in [e[0] for e in valid_item_ids]:
            print(f"Item ref {item_ref} not accessible!")
            return
    except Exception as e:
        print(f"Error in remove_user: {e}")
        conn.rollback()

    # make sure unit_ref is in the items
    try:
        cur.execute("""
            SELECT id 
            FROM units 
            WHERE ( user_id = %s )
            or ( user_id = %s )
        """, (session["user_id"], everyone_user_id))
        valid_unit_ids = cur.fetchall()
        if unit_ref not in [e[0] for e in valid_item_ids]:
            print(f"Unit ref {unit_ref} not accessible!")
            return
    except Exception as e:
        print(f"Error in remove_user: {e}")
        conn.rollback()

    # add the thing
    try:
        cur.execute("""
            INSERT INTO items_units_pivot (user_id, item_ref, unit_ref) 
            VALUES (%s, %s, %s)
        """, (session["user_id"], item_ref, unit_ref))
        conn.commit()
    except Exception as e:
        print(f"Error in remove_user: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

# [18] register new user
# user input: username, email (optional)
# add to users database: username, email
# handle db errors
# return
def register_user(username, email=None):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            INSERT INTO users (username, email)
            VALUES (%s, %s)
        """, (username, email))
        conn.commit()
    except Exception as e:
        print(f"Error in register_user: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

# [19] login user
# purpose: establish who the user says they are. only if the username exists.
# user input: username
# check the database for the username.
# (if the username is in the db) set session["username"] to the username
# (else) do nothing
# return
def login_user(username):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT id FROM users WHERE username = %s
        """, (username,))
        result = cur.fetchone()
        if result:
            session["user_id"] = int(result[0]) # store the user ID in the session
            print(f"User {username} logged in.")
        else:
            print(f"Username {username} does not exist.")
    except Exception as e:
        print(f"Error in login_user: {e}")
    finally:
        cur.close()
        conn.close()

# [20] remove user
# (this function modifies the database, do standard connection and cursor open and close)
# user input: username
# check the database for the username
# (if the username is in the db) remove user row from the db
# (else) do nothing
# handle db errors
# return
def remove_user(username):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 
                FROM users 
                WHERE username = %s
            );

        """, (username,))
        result = cur.fetchone()
    except Exception as e:
            print(f"Error in remove_user: {e}")
            conn.rollback()

    if result[0]:
        try:
            cur.execute("""
                DELETE FROM users WHERE username = %s
            """, (username,))
            conn.commit()
            print(f"User {username} removed.")
        except Exception as e:
            print(f"Error in remove_user: {e}")
            conn.rollback()
    else:
        print(f'User {username} not found, doing nothing...')
    
    cur.close()
    conn.close()

def create_app():
    return app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)