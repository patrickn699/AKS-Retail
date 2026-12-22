import os
import struct
from azure.identity import DefaultAzureCredential
import pyodbc

pyodbc.pooling = False
credential = DefaultAzureCredential()

def get_connection():
    token = credential.get_token("https://database.windows.net/.default").token
    encoded = token.encode("utf-16-le")
    packed = struct.pack(f"<I{len(encoded)}s", len(encoded), encoded)
    server = os.environ["SQL_SERVER"]
    if not server.endswith(".database.windows.net"):
        server += ".database.windows.net"
    connection_string = (
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER=tcp:{server},1433;"
        f"DATABASE={os.environ['SQL_DATABASE']};"
        "Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;"
    )
    return pyodbc.connect(connection_string, attrs_before={1256: packed}, timeout=30)
