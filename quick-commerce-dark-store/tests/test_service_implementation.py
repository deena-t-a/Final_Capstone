import unittest
from unittest.mock import patch

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl


class TestQuickCommerceServiceImpl(unittest.TestCase):

    @patch(
        "dao.quick_commerce_service_impl.MongoActivityLogger"
    )
    def test_service_implementation_can_be_created(
        self, mock_logger
    ):
        service = QuickCommerceServiceImpl()

        self.assertIsNotNone(service)
        self.assertIsNotNone(service.activity_logger)

    @patch(
        "dao.quick_commerce_service_impl.MongoActivityLogger"
    )
    def test_rollback_helper(self, mock_logger):
        service = QuickCommerceServiceImpl()

        mock_connection = unittest.mock.Mock()

        service._rollback(mock_connection)

        mock_connection.rollback.assert_called_once()


if __name__ == "__main__":
    unittest.main()
