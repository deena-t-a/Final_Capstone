from datetime import datetime, timezone

from util.mongo_connection import MongoConnection


class MongoActivityLogger:
    """
    Handles activity logging and retrieval using MongoDB.
    """

    COLLECTION_NAME = "activity_log"

    def __init__(self):
        self.database = MongoConnection.get_database()
        self.collection = self.database[self.COLLECTION_NAME]

        # Indexes improve searching and reporting performance.
        self.collection.create_index("record_id")
        self.collection.create_index("timestamp")

    def log_activity(
        self,
        operation: str,
        record_id,
        actor: str,
        details: dict
    ) -> None:
        """
        Insert one activity record into MongoDB.
        """

        activity = {
            "operation": operation,
            "record_id": str(record_id),
            "actor": actor,
            "timestamp": datetime.now(timezone.utc),
            "details": details
        }

        self.collection.insert_one(activity)

    def find_by_record_id(self, record_id) -> list[dict]:
        """
        Retrieve all activities related to a record.
        """

        cursor = self.collection.find(
            {"record_id": str(record_id)}
        ).sort("timestamp", -1)

        return list(cursor)

    def find_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime
    ) -> list[dict]:
        """
        Retrieve activities within a date range.
        """

        cursor = self.collection.find({
            "timestamp": {
                "$gte": start_date,
                "$lte": end_date
            }
        }).sort("timestamp", -1)

        return list(cursor)

    def count_by_operation(self) -> list[dict]:
        """
        Count how many times each operation was performed.
        """

        pipeline = [
            {
                "$group": {
                    "_id": "$operation",
                    "total_operations": {"$sum": 1}
                }
            },
            {
                "$sort": {"total_operations": -1}
            }
        ]

        return list(self.collection.aggregate(pipeline))
