from flask import Flask, render_template, request, redirect, url_for, session

class DBChecks:

    @classmethod
    def check_if_user_logged_in(cls):
        if not (session.get("user_id") and session.get("user_id") > 0):
            print("No user logged in, cannot add custom user unit!")
            return False
        return True

    @classmethod
    def check_if_db_exists(cls, cur, conn, db_name: str="") -> bool:
        if db_name.endswith("_id_seq"):
            print(f"Do not check database {db_name} as it is a sequence!")
            return False
        try:
            cur.execute(
                "SELECT to_regclass( %s ) IS NOT NULL;",
                (f"public.{db_name}",)
            )
            result = cur.fetchone()[0]
            if not result:
                print(f"Database {db_name} does not exist!")
                return False
            return True
        except Exception as e:
            print(f"Error in check_if_db_exists: {e}")
            conn.rollback()
            return False

    @classmethod
    def get_everyone_user_id(cls, cur, conn):
        # get the user id for "everyone"
        try:
            cur.execute("SELECT id FROM users WHERE username = 'everyone';")
            result = cur.fetchone()
            if not result:
                print("Everyone user not found!")
                return None
            return result[0]
        except Exception as e:
            print(f"Error in get_everyone_user_id: {e}")
            conn.rollback()
            return None

    @classmethod
    def check_row_id_accessible_to_user(cls, cur, conn, row_id: int=0, db_name: str="") -> bool:

        if not cls.check_if_db_exists(cur, conn, db_name):
            return False

        everyone_user_id = cls.get_everyone_user_id(cur, conn)
        if everyone_user_id is None:
            print("Everyone user ID not found!")
            return False
        # make sure row_id is in the items
        try:
            # cur.execute("""
            #     SELECT id 
            #     FROM %s 
            #     WHERE ( user_id = %s )
            #     or ( user_id = %s )
            # """, (db_name, session["user_id"], everyone_user_id))
            ALLOWED_TABLES = [
                "categories",
                "categories_questions_pivot",
                "daily_qas_bool",
                "daily_qas_float",
                "daily_qas_int",
                "items",
                "items_units_pivot",
                "question_desc",
                "units",
                "user_item_question_answers",
                "user_item_questions",
                "users"
            ]

            if db_name not in ALLOWED_TABLES:
                return False

            query = f"""
                SELECT EXISTS (
                    SELECT 1
                    FROM {db_name}
                    WHERE id = %s
                    AND (user_id = %s OR user_id = %s)
                )
            """

            if not cls.check_if_user_logged_in():
                return False

            cur.execute(query, (row_id, session["user_id"], everyone_user_id))
            result = cur.fetchone()[0]
            if not result:
                print(f"Row ID {row_id} not accessible!")
            return result
        except Exception as e:
            print(f"Error in check_row_id_accessible_to_user: {e}")
            conn.rollback()
            return False