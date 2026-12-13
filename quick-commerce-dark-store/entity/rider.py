class Rider:
    def __init__(
        self,
        rider_id=None,
        rider_name="",
        phone="",
        vehicle_number=None,
        is_available=True
    ):    
        self._rider_id = rider_id
        self._rider_name = rider_name
        self._phone = phone
        self._vehicle_number = vehicle_number
        self._is_available = is_available

    @property
    def rider_id(self):
        return self._rider_id

    @rider_id.setter
    def rider_id(self, value):
        self._rider_id = value

    @property
    def rider_name(self):
        return self._rider_name

    @rider_name.setter
    def rider_name(self, value):
        self._rider_name = value

    @property
    def phone(self):
        return self._phone

    @phone.setter
    def phone(self, value):
        self._phone = value

    @property
    def vehicle_number(self):
        return self._vehicle_number

    @vehicle_number.setter
    def vehicle_number(self, value):
        self._vehicle_number = value

    @property
    def is_available(self):
        return self._is_available

    @is_available.setter
    def is_available(self, value):
        self._is_available = value       