# Customer Details
from database import db_query
from werkzeug.security import generate_password_hash

class Customer:
    def __init__(self, username, password, name, age, city, account_number):
        self.__username = username
        # Hash the password for security
        self.__password = generate_password_hash(password)
        self.__name = name
        self.__age = age
        self.__city = city
        self.__account_number = account_number

    def createuser(self):
        # Using parameterized query for SQL injection protection
        db_query(
            "INSERT INTO customers (username, password, name, age, city, balance, account_number, status) "
            "VALUES (%s, %s, %s, %s, %s, 0, %s, 1)",
            (self.__username, self.__password, self.__name, self.__age, self.__city, self.__account_number)
        )