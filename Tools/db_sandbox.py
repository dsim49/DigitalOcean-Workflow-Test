# connect_to_db.py

import pg8000
from dotenv import load_dotenv
import os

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

    # # Connect to the databases
    # connection_secondary = pg8000.connect(
    #     host=DB_HOST,
    #     database=SECONDARY_DB_NAME,
    #     user=DB_USER,
    #     password=DB_PASSWORD,
    #     port=DB_PORT
    # )
    # print("Connection successful to secondary!")

    # Query the primary database
    cursor = connection_primary.cursor()
    query = "SELECT * FROM contacts;"
    cursor.execute(query)
    records = cursor.fetchall()

    # Print the results
    print("Contacts:")
    for record in records:
        print(record)
    
    breakpoint()
    
    cursor.close()
    
    # # Query the secondary database
    # cursor = connection_secondary.cursor()
    # query = "SELECT * FROM contacts;"
    # cursor.execute(query)
    # records = cursor.fetchall()

    # # Print the results
    # print("Contacts:")
    # for record in records:
    #     print(record)
    
    
    # cursor.close()

    # Close the connections
    connection_primary.close()
    # connection_secondary.close()

except Exception as e:
    print("An error occurred:", e)