import unittest

from util.sql_server_connection import SQLServerConnection
from util.mongo_connection import MongoConnection


class TestDatabaseIntegration(unittest.TestCase):

    def test_sql_server_real_connection(self):
        connection = SQLServerConnection.get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute("""
                SELECT DB_NAME(), @@SERVERNAME
            """)

            database_name, server_name = cursor.fetchone()

            self.assertEqual(database_name, "QuickCommerceDB")
            self.assertIsNotNone(server_name)

            print("SQL Server:", database_name, server_name)

        finally:
            cursor.close()

    def test_mongodb_real_connection(self):
        database = MongoConnection.get_database()

        result = database.command("ping")

        self.assertEqual(result["ok"], 1.0)
        self.assertEqual(database.name, "QuickCommerceLogs")

        print("MongoDB:", database.name, "connected successfully")


if __name__ == "__main__":
    unittest.main()
