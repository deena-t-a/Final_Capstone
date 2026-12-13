class DarkStore:

    def __init__(self, store_id=None, store_name="", address="", city="", pincode="", is_active=True):
        self._store_id = store_id,
        self._store_name = store_name
        self._address = address
        self._city = city
        self._pincode = pincode
        self._is_active = is_active

    @property
    def store_id(self):
        return self._store_id

    @store_id.setter
    def store_id(self, value):
        self._store_id = value

    @property
    def store_name(self):
        return self._store_name

    @store_name.setter
    def store_name(self, value):
        self._store_name = value

    @property
    def address(self):
        return self._address

    @address.setter
    def address(self, value):
        self._address = value

    @property
    def city(self):
        return self._city

    @city.setter
    def city(self, value):
        self._city = value

    @property
    def pincode(self):
        return self._pincode

    @pincode.setter
    def pincode(self, value):
        self._pincode = value

    @property
    def is_active(self):
        return self._is_active

    @is_active.setter
    def is_active(self, value):
        self._is_active = value