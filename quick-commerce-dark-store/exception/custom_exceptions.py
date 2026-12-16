class QuickCommerceException(Exception):
    pass

class InsufficientStockException(QuickCommerceException):
    pass

class ExpiredStockException(QuickCommerceException):
    pass

class InvalidCouponException(QuickCommerceException):
    pass

class InvalidOrderStateException(QuickCommerceException):
    pass

class RecordNotFoundException(QuickCommerceException):
    pass

class ValidationException(QuickCommerceException):
    pass

