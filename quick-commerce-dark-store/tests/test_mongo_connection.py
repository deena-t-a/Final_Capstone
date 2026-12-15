import unittest

from util.mongo_connection import MongoConnection


class TestMongoConnection(unittest.TestCase):

    def test_mongodb_connection(self):

        try:
            database = MongoConnection.get_database()

            self.assertEqual(
                database.name,
                "QuickCommerceLogs"
            )

            result = database.command("ping")

            self.assertEqual(result["ok"], 1.0)

            print("MongoDB connected successfully!")
            print("Database:", database.name)

        finally:
            MongoConnection.close_connection()


if __name__ == "__main__":
    unittest.main()
