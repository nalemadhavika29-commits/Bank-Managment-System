
import sqlite3

conn = sqlite3.connect("bank.db")

print("Database Tables:")

tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

for table in tables:
    print(table[0])

print("\nAccount Details:")

accounts = conn.execute(
    "SELECT * FROM accounts"
).fetchall()

for account in accounts:
    print(account)

print("\nTransaction Details:")

transactions = conn.execute(
    "SELECT * FROM transactions"
).fetchall()

for transaction in transactions:
    print(transaction)

conn.close()
