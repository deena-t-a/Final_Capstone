import unittest

from exception import (
    QuickCommerceException,
    InsufficientStockException,
    ExpiredStockException,
    InvalidCouponException,
    InvalidOrderStateException,
    RecordNotFoundException,
    ValidationException
)


class TestCustomExceptions(unittest.TestCase):

    def test_insufficient_stock_exception(self):

        with self.assertRaises(InsufficientStockException):
            raise InsufficientStockException(
                "Requested quantity exceeds available stock"
            )

    def test_expired_stock_exception(self):

        with self.assertRaises(ExpiredStockException):
            raise ExpiredStockException(
                "This batch has expired"
            )

    def test_invalid_coupon_exception(self):

        with self.assertRaises(InvalidCouponException):
            raise InvalidCouponException(
                "Coupon is not valid"
            )

    def test_invalid_order_state_exception(self):

        with self.assertRaises(InvalidOrderStateException):
            raise InvalidOrderStateException(
                "Order cannot be delivered in its current state"
            )

    def test_record_not_found_exception(self):

        with self.assertRaises(RecordNotFoundException):
            raise RecordNotFoundException(
                "Product not found"
            )

    def test_validation_exception(self):

        with self.assertRaises(ValidationException):
            raise ValidationException(
                "Product name cannot be empty"
            )

    def test_all_exceptions_inherit_from_base(self):

        exceptions = [
            InsufficientStockException,
            ExpiredStockException,
            InvalidCouponException,
            InvalidOrderStateException,
            RecordNotFoundException,
            ValidationException
        ]

        for exception_class in exceptions:
            self.assertTrue(
                issubclass(exception_class, QuickCommerceException)
            )


if __name__ == "__main__":
    unittest.main()
