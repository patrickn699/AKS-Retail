import os
import pyodbc
import struct 
from azure.identity import DefaultAzureCredential


SERVER = os.environ["SQL_SERVER"]
DATABASE = os.environ["SQL_DATABASE"]

credential = DefaultAzureCredential()

SQL_COPT_SS_ACCESS_TOKEN = 1256


def get_connection():

    token = credential.get_token(
        "https://database.windows.net/.default"
    )

    token_bytes = token.token.encode("utf-16-le")

    token_struct = struct.pack(
        f"<I{len(token_bytes)}s",
        len(token_bytes),
        token_bytes
    )

    conn_str = (
        "Driver={ODBC Driver 18 for SQL Server};"
        f"Server=tcp:{SERVER}.database.windows.net,1433;"
        f"Database={DATABASE};"
        "Encrypt=yes;"
        "TrustServerCertificate=no;"
        "Connection Timeout=30;"
    )

    conn = pyodbc.connect(conn_str,
        attrs_before={
            SQL_COPT_SS_ACCESS_TOKEN: token_struct
        })

    print(f"Connected to SQL Server: {SERVER}", conn)

    return conn
        