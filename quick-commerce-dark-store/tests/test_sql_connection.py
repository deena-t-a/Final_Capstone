import unittest

from util.sql_server_connection import SQLServerConnection


class TestSQLServerConnection(unittest.TestCase):

    def test_database_connection(self):

        connection = None
        cursor = None

        try:
            connection = SQLServerConnection.get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "SELECT DB_NAME(), @@SERVERNAME"
            )

            result = cursor.fetchone()

            database_name = result[0]
            server_name = result[1]

            print("Connected successfully!")
            print("Database:", database_name)
            print("Server:", server_name)

            self.assertEqual(database_name, "QuickCommerceDB")
            self.assertIsNotNone(server_name)

        finally:
            if cursor is not None:
                cursor.close()

            SQLServerConnection.close_connection()


if __name__ == "__main__":
    unittest.main()
