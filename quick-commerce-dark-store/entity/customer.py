class Customer:
    def __init__(
        self,
        customer_id=None,
        customer_name="",
        email=None,
        phone="",
        address=""           
    ):
        self._customer_id = customer_id
        self._customer_name = customer_name
        self._email = email
        self._phone = phone
        self._address = address

    @property
    def customer_id(self):
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value):
        self._customer_id = value

    @property
    def customer_name(self):
        return self._customer_name

    @customer_name.setter
    def customer_name(self, value):
        self._customer_name = value

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        self._email = value

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        self._phone = value

    @property
    def address(self):
        return self._address

    @address.setter
    def address(self, value):
        self._address = value     