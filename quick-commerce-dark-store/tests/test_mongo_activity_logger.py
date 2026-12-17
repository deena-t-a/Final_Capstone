import unittest
from datetime import datetime, timezone, timedelta

from dao.mongo_activity_logger import MongoActivityLogger


class TestMongoActivityLogger(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.logger = MongoActivityLogger()

    def test_log_activity(self):
        self.logger.log_activity(
            operation="TEST_OPERATION",
            record_id=9999,
            actor="test_user",
            details={"message": "Testing activity logging"}
        )

        records = self.logger.find_by_record_id(9999)

        self.assertTrue(
            any(record["operation"] == "TEST_OPERATION"
                for record in records)
        )

    def test_find_by_record_id(self):
        records = self.logger.find_by_record_id(9999)

        self.assertIsInstance(records, list)

    def test_find_by_date_range(self):
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=1)

        records = self.logger.find_by_date_range(
            start_date,
            end_date
        )

        self.assertIsInstance(records, list)

    def test_count_by_operation(self):
        results = self.logger.count_by_operation()

        self.assertIsInstance(results, list)


if __name__ == "__main__":
    unittest.main()
