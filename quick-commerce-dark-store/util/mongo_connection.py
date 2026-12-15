from pymongo import MongoClient

from util.property_reader import PropertyReader

class MongoConnection:
    _client = None

    @staticmethod
    def get_database():
        if MongoConnection._client is None:
            property_reader = PropertyReader()

            settings = property_reader.get_mongodb_settings()

            MongoConnection._client = MongoClient(
                settings["uri"],
                serverSelectionTimeoutMS=5000
            )
            MongoConnection._client.admin.command("ping")

        settings = PropertyReader().get_mongodb_settings()

        return MongoConnection._client[settings["database"]]

    @staticmethod
    def close_connection():
        if MongoConnection._client is not None:
            MongoConnection._client.close()

        MongoConnection._client = None