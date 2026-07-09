# Database Management Banking
import os
import sqlite3

# Try importing mysql.connector. If not installed or fails, default to sqlite3.
try:
    import mysql.connector as mysql_sql
    HAS_MYSQL_CONNECTOR = True
except ImportError:
    HAS_MYSQL_CONNECTOR = False

DB_TYPE = "sqlite"  # Default
mysql_config = {}

if HAS_MYSQL_CONNECTOR:
    # Check if MySQL variables are set in env; otherwise try default localhost
    host = os.environ.get("DB_HOST", "localhost")
    user = os.environ.get("DB_USER", "root")
    passwd = os.environ.get("DB_PASSWORD")  # If no password is provided in env, don't default blindly unless local
    database = os.environ.get("DB_NAME", "bank")
    
    # If environment provides DB config, or we want to try local mysql:
    if os.environ.get("DB_HOST") or os.environ.get("DB_USER") or passwd:
        mysql_config = {
            "host": host,
            "user": user,
            "passwd": passwd or "9927091614",
            "database": database
        }
        DB_TYPE = "mysql"
    else:
        # Check if local mysql is reachable
        try:
            conn = mysql_sql.connect(host=host, user=user, passwd=passwd or "9927091614", database=database)
            conn.close()
            mysql_config = {
                "host": host,
                "user": user,
                "passwd": passwd or "9927091614",
                "database": database
            }
            DB_TYPE = "mysql"
        except Exception:
            DB_TYPE = "sqlite"

if os.environ.get("VERCEL") or os.environ.get("NOW_REGION"):
    DB_FILE = "/tmp/bank.db"
else:
    DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bank.db")

def get_db_connection():
    if DB_TYPE == "mysql" and HAS_MYSQL_CONNECTOR:
        return mysql_sql.connect(
            host=mysql_config["host"],
            user=mysql_config["user"],
            password=mysql_config["passwd"],
            database=mysql_config["database"]
        )
    else:
        conn = sqlite3.connect(DB_FILE)
        # Return rows as tuples/dicts if needed, but tuples maintain compatibility
        return conn

def db_query(query, params=None):
    """
    Executes a query safely.
    Replaces %s with ? automatically if using SQLite to allow write-once parameterized queries.
    """
    if params is None:
        params = ()
        
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        # Unify placeholder syntax
        if DB_TYPE == "sqlite":
            query = query.replace("%s", "?")
            
        cursor.execute(query, params)
        
        # If it's a SELECT query, fetch results
        if query.strip().upper().startswith("SELECT"):
            result = cursor.fetchall()
        else:
            conn.commit()
            result = None
            
        return result
    finally:
        conn.close()

def create_tables():
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # Create customers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                username VARCHAR(20) PRIMARY KEY,
                password VARCHAR(255) NOT NULL,
                name VARCHAR(50) NOT NULL,
                age INTEGER NOT NULL,
                city VARCHAR(50) NOT NULL,
                balance INTEGER NOT NULL DEFAULT 0,
                account_number INTEGER UNIQUE NOT NULL,
                status BOOLEAN NOT NULL DEFAULT 1
            )
        ''')
        
        # Create consolidated transactions table
        if DB_TYPE == "mysql":
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(20) NOT NULL,
                    timedate VARCHAR(30) NOT NULL,
                    account_number INTEGER NOT NULL,
                    remarks VARCHAR(100) NOT NULL,
                    amount INTEGER NOT NULL
                )
            ''')
        else:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username VARCHAR(20) NOT NULL,
                    timedate VARCHAR(30) NOT NULL,
                    account_number INTEGER NOT NULL,
                    remarks VARCHAR(100) NOT NULL,
                    amount INTEGER NOT NULL
                )
            ''')
        conn.commit()
    finally:
        conn.close()

# Initialize tables
create_tables()