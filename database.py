
import os
import tempfile
import mysql.connector
import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def get_setting(key):
    value = os.getenv(key)

    if value:
        return value

    try:
        return st.secrets.get(key)
    except Exception:
        return None


def get_connection():
    try:
        ca_value = get_setting("DB_SSL_CA")

        if not ca_value:
            print("SSL certificate not configured.")
            return None

        if "-----BEGIN CERTIFICATE-----" in ca_value:
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".pem",
                delete=False
            ) as cert_file:
                cert_file.write(ca_value)
                ca_path = cert_file.name
        else:
            ca_path = ca_value

        connection = mysql.connector.connect(
            host=get_setting("DB_HOST"),
            port=int(get_setting("DB_PORT")),
            user=get_setting("DB_USER"),
            password=get_setting("DB_PASSWORD"),
            database=get_setting("DB_NAME"),
            ssl_ca=ca_path,
            ssl_verify_cert=True,
            ssl_verify_identity=True
        )

        if connection.is_connected():
            print("MySQL connected successfully!")

        return connection

    except Exception as error:
        print("Database connection failed:", error)
        return None
