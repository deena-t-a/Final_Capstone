import configparser
from pathlib import Path

class PropertyReader:
    def __init__(self, config_file=None):
        project_root = Path(__file__).resolve().parents[1]

        if config_file is None:
            config_file = project_root / "config.ini" 

        self.config = configparser.ConfigParser(
            interpolation=None
        )

        loaded_files = self.config.read(config_file)

        if not loaded_files:
            raise FileNotFoundError(
                f"Configuration file not found: {config_file}"
            )

    @staticmethod
    def _odbc_value(value):
        """
        Escape a value for use inside an ODBC braced value.
        """
        return "{" + str(value).replace("}", "}}") + "}"

    def get_sql_server_connection_string(self):

        settings = self.config["sqlserver"]

        driver = settings["driver"]
        server = settings["server"]
        database = settings["database"]

        port = settings.get("port", "").strip()

        if port:
            server = f"{server},{port}"

        connection_string = (
            f"DRIVER={self._odbc_value(driver)};"
            f"SERVER={self._odbc_value(server)};"
            f"DATABASE={self._odbc_value(database)};"
        )

        trusted_connection = settings.getboolean(
            "trusted_connection",
            fallback=False
        )

        if trusted_connection:
            connection_string += "Trusted_Connection=yes;"
        else:
            username = settings["username"]
            password = settings["password"]

            connection_string += (
                f"UID={self._odbc_value(username)};"
                f"PWD={self._odbc_value(password)};"
            )

        trust_certificate = settings.getboolean(
            "trust_server_certificate",
            fallback=False
        )

        if trust_certificate:
            connection_string += "TrustServerCertificate=yes;"

        return connection_string

    def get_mongodb_settings(self):

        settings = self.config["mongodb"]

        return {
            "uri": settings["uri"],
            "database": settings["database"]
        }
