import os
import mysql.connector
from mysql.connector import pooling
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Global connection pool configuration (initial value)
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "placement_analytics_db"),
    "port": int(os.getenv("DB_PORT", 3306))
}

_connection_pool = None

def init_connection_pool(config_overrides=None):
    """
    Initializes a connection pool with standard or custom configuration overrides.
    """
    global _connection_pool, DB_CONFIG
    if config_overrides:
        DB_CONFIG.update(config_overrides)
    
    try:
        # Create a connection pool to handle multiple connections efficiently
        _connection_pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="placement_pool",
            pool_size=5,
            pool_reset_session=True,
            **DB_CONFIG
        )
        return True, "Connection pool initialized successfully!"
    except mysql.connector.Error as err:
        return False, f"Failed to connect to MySQL: {err}"

def get_db_connection():
    """
    Obtains a connection from the connection pool. Automatically initializes it if not yet created.
    """
    global _connection_pool
    if _connection_pool is None:
        success, msg = init_connection_pool()
        if not success:
            raise ConnectionError(msg)
    
    return _connection_pool.get_connection()

def run_query(query, params=None):
    """
    Executes a SELECT query and returns the output as a Pandas DataFrame.
    Automatically handles connection opening and closing.
    """
    conn = None
    try:
        conn = get_db_connection()
        # Using pandas read_sql to load query results directly into a DataFrame
        df = pd.read_sql(query, conn, params=params)
        return df
    except Exception as e:
        print(f"Database Query Error: {e}")
        # Return empty DataFrame in case of error
        return pd.DataFrame()
    finally:
        if conn and conn.is_connected():
            conn.close()

def execute_dml(query, params=None):
    """
    Executes an INSERT, UPDATE, or DELETE query and commits the transaction.
    Returns the number of affected rows.
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        return cursor.rowcount
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Database DML Error: {e}")
        raise e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def get_eligible_students_proc(job_id):
    """
    Calls the stored procedure sp_get_eligible_students to find students meeting criteria for a job.
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Call stored procedure
        cursor.callproc("sp_get_eligible_students", [job_id])
        
        # Fetch results
        results = []
        for result in cursor.stored_results():
            columns = [col[0] for col in result.description]
            rows = result.fetchall()
            results.append(pd.DataFrame(rows, columns=columns))
            
        if results:
            return results[0]
        return pd.DataFrame()
    except Exception as e:
        print(f"Error calling sp_get_eligible_students: {e}")
        return pd.DataFrame()
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

def record_placement_acceptance_proc(offer_id):
    """
    Calls the stored procedure sp_record_placement_acceptance inside a transaction.
    """
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Output parameter in mysql.connector callproc is represented by passing variable name or returning tuple
        args = [offer_id, ""]
        result_args = cursor.callproc("sp_record_placement_acceptance", args)
        
        # Commit (handled inside procedure, but safe to commit)
        conn.commit()
        return True, result_args[1] # Returns success flag and the status message from the procedure
    except Exception as e:
        print(f"Error calling sp_record_placement_acceptance: {e}")
        return False, str(e)
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
