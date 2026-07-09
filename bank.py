# Bank Services
from database import db_query
import datetime

class Bank:
    def __init__(self, username, account_number):
        self.__username = username
        self.__account_number = account_number

    def create_transaction_table(self):
        # Deprecated: The unified transactions table is created in database.py
        pass

    def balanceequiry(self):
        temp = db_query("SELECT balance FROM customers WHERE username = %s", (self.__username,))
        if temp:
            print(f"{self.__username} Balance is {temp[0][0]}")
            return temp[0][0]
        else:
            print("User not found.")
            return 0

    def deposit(self, amount):
        temp = db_query("SELECT balance FROM customers WHERE username = %s", (self.__username,))
        if not temp:
            print("User not found.")
            return
        
        new_balance = amount + temp[0][0]
        db_query("UPDATE customers SET balance = %s WHERE username = %s", (new_balance, self.__username))
        
        # Log to unified transactions table
        db_query(
            "INSERT INTO transactions (username, timedate, account_number, remarks, amount) VALUES (%s, %s, %s, %s, %s)",
            (self.__username, str(datetime.datetime.now()), self.__account_number, "Amount Deposit", amount)
        )
        
        self.balanceequiry()
        print(f"{self.__username} Amount is Successfully Deposited into Your Account {self.__account_number}")

    def withdraw(self, amount):
        temp = db_query("SELECT balance FROM customers WHERE username = %s", (self.__username,))
        if not temp:
            print("User not found.")
            return

        current_balance = temp[0][0]
        if amount > current_balance:
            print("Insufficient Balance Please Deposit Money")
        else:
            new_balance = current_balance - amount
            db_query("UPDATE customers SET balance = %s WHERE username = %s", (new_balance, self.__username))
            
            # Log to unified transactions table
            db_query(
                "INSERT INTO transactions (username, timedate, account_number, remarks, amount) VALUES (%s, %s, %s, %s, %s)",
                (self.__username, str(datetime.datetime.now()), self.__account_number, "Amount Withdraw", amount)
            )
            
            self.balanceequiry()
            print(f"{self.__username} Amount is Successfully Withdrawn from Your Account {self.__account_number}")

    def fundtransfer(self, receive_account, amount):
        temp = db_query("SELECT balance FROM customers WHERE username = %s", (self.__username,))
        if not temp:
            print("User not found.")
            return

        current_balance = temp[0][0]
        if amount > current_balance:
            print("Insufficient Balance Please Deposit Money")
        else:
            temp2 = db_query("SELECT username, balance FROM customers WHERE account_number = %s", (receive_account,))
            if not temp2:
                print("Account Number Does not Exist")
            else:
                receiver_username, receiver_balance = temp2[0]
                
                new_sender_balance = current_balance - amount
                new_receiver_balance = receiver_balance + amount
                
                db_query("UPDATE customers SET balance = %s WHERE username = %s", (new_sender_balance, self.__username))
                db_query("UPDATE customers SET balance = %s WHERE account_number = %s", (new_receiver_balance, receive_account))
                
                # Log transaction for receiver
                db_query(
                    "INSERT INTO transactions (username, timedate, account_number, remarks, amount) VALUES (%s, %s, %s, %s, %s)",
                    (receiver_username, str(datetime.datetime.now()), self.__account_number, f"Fund Transfer From {self.__account_number}", amount)
                )
                
                # Log transaction for sender
                db_query(
                    "INSERT INTO transactions (username, timedate, account_number, remarks, amount) VALUES (%s, %s, %s, %s, %s)",
                    (self.__username, str(datetime.datetime.now()), self.__account_number, f"Fund Transfer -> {receive_account}", amount)
                )
                
                self.balanceequiry()
                print(f"{self.__username} Amount is Successfully Transferred from Your Account {self.__account_number}")
