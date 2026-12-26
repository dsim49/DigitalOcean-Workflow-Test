# db_sandbox.py

from flask import Flask, render_template, request, redirect, url_for, session
from dotenv import load_dotenv
import pg8000
import os

from app import app, register_user, login_user, remove_user, add_custom_item, add_custom_unit, add_pivot_items_units

# Load environment variables from .env file
load_dotenv()

# Database connection details
DB_HOST = os.getenv("DB_HOST")
PRIMARY_DB_NAME = os.getenv("PRIMARY_DB_NAME")
SECONDARY_DB_NAME = os.getenv("SECONDARY_DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_PORT = int(os.getenv("DB_PORT"))

try:
    # Connect to the databases
    connection_primary = pg8000.connect(
        host=DB_HOST,
        database=PRIMARY_DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT
    )
    print("Connection successful to primary!")

    cursor = connection_primary.cursor()

    with app.test_request_context():
        print("breakpoint")
        register_user("fakeuser2")
        login_user("fakeuser2")
        add_custom_unit("custom_unit_1")
        add_pivot_items_units(2,1)

    cursor.close()
    connection_primary.close()

except Exception as e:
    print("An error occurred:", e)