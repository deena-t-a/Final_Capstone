import pyodbc

from util.property_reader import PropertyReader

class SQLServerConnection:
    _connection = None

    @staticmethod
    def get_connection():
        if (
            SQLServerConnection._connection is None or 
            SQLServerConnection._connection.closed
        ):
            property_reader = PropertyReader()
            connection_string = ( property_reader.get_sql_server_connection_string() )

            SQLServerConnection._connection = pyodbc.connect(
                connection_string,
                timeout=10,
                autocommit=False
            )
        return SQLServerConnection._connection

    @staticmethod
    def close_connection():
        if (
            SQLServerConnection._connection is not None and
            not SQLServerConnection._connection.closed
        ):
            SQLServerConnection._connection.close()

        SQLServerConnection._connection = None