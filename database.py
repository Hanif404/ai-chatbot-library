import sqlite3
import os
import random
from datetime import datetime, timedelta
import sqlite3
import names
import faker
from typing import List, Dict, Any, Optional

DB_PATH = "library_data.db"

def init_database():
    """
    Initialize the database with sample tables if they don't exist
    """
    # Create the database file if it doesn't exist
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create anggota table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS anggota (
        id_anggota INTEGER PRIMARY KEY,
        nama TEXT NOT NULL,
        alamat TEXT,
        no_telp TEXT,
        email TEXT,
        tgl_daftar DATE
    )
    """)

    # Create rak table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rak (
        id_rak INTEGER PRIMARY KEY,
        nama_rak TEXT NOT NULL,
        lokasi_rak TEXT NOT NULL
    )
    """)

    # Create buku table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS buku (
        id_buku INTEGER PRIMARY KEY,
        judul_buku TEXT NOT NULL,
        pengarang TEXT NOT NULL,
        penerbit TEXT NOT NULL,
        tahun_terbit INTEGER NOT NULL,
        isbn TEXT NOT NULL,
        id_rak INTEGER,
        FOREIGN KEY (id_rak) REFERENCES rak(id_rak)
    )
    """)

    # Create stokbuku table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS buku_stok (
        id_stok INTEGER PRIMARY KEY,
        id_buku INTEGER,
        jumlah INTEGER NOT NULL,
        FOREIGN KEY (id_buku) REFERENCES buku(id_buku)
    )
    """)

    # Create peminjaman table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS peminjaman (
        id_peminjaman INTEGER PRIMARY KEY,
        id_anggota INTEGER,
        id_buku INTEGER,
        tgl_peminjaman DATE NOT NULL,
        tgl_pengembalian DATE,
        FOREIGN KEY (id_anggota) REFERENCES anggota(id_anggota),
        FOREIGN KEY (id_buku) REFERENCES buku(id_buku)
    )
    """)

    # Insert sample data only if tables are empty
    if cursor.execute("SELECT COUNT(*) FROM anggota").fetchone()[0] == 0:
        fake = faker.Faker()

        # Generate 1000 anggota records
        for i in range(1000):
            nama = names.get_full_name()
            alamat = fake.address()
            no_telp = fake.phone_number()
            email = fake.email()
            tgl_daftar = fake.date_between(start_date='-5y', end_date='today')
            
            cursor.execute("""
                INSERT INTO anggota (nama, alamat, no_telp, email, tgl_daftar)
                VALUES (?, ?, ?, ?, ?)
            """, (nama, alamat, no_telp, email, tgl_daftar))

        # Generate 1000 rak records
        lokasi_list = ['Lantai 1', 'Lantai 2', 'Lantai 3']
        for i in range(1000):
            nama_rak = f'Rak-{i+1}'
            lokasi_rak = random.choice(lokasi_list)
            
            cursor.execute("""
                INSERT INTO rak (nama_rak, lokasi_rak)
                VALUES (?, ?)
            """, (nama_rak, lokasi_rak))

        # Generate 1000 buku records
        for i in range(1000):
            judul = fake.catch_phrase()
            pengarang = names.get_full_name()
            penerbit = fake.company()
            tahun_terbit = random.randint(1990, 2023)
            isbn = fake.isbn13()
            id_rak = random.randint(1, 1000)
            
            cursor.execute("""
                INSERT INTO buku (judul_buku, pengarang, penerbit, tahun_terbit, isbn, id_rak)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (judul, pengarang, penerbit, tahun_terbit, isbn, id_rak))

        # Generate 1000 buku_stok records
        for i in range(1000):
            id_buku = i + 1
            jumlah = random.randint(1, 50)
            
            cursor.execute("""
                INSERT INTO buku_stok (id_buku, jumlah)
                VALUES (?, ?)
            """, (id_buku, jumlah))

        # Generate 1000 peminjaman records
        for i in range(1000):
            id_anggota = random.randint(1, 1000)
            id_buku = random.randint(1, 1000)
            tgl_peminjaman = fake.date_between(start_date='-1y', end_date='today')
            tgl_pengembalian = tgl_peminjaman + timedelta(days=random.randint(1, 30))
            
            cursor.execute("""
                INSERT INTO peminjaman (id_anggota, id_buku, tgl_peminjaman, tgl_pengembalian)
                VALUES (?, ?, ?, ?)
            """, (id_anggota, id_buku, tgl_peminjaman, tgl_pengembalian))
    
    conn.commit()
    conn.close()

    return "Database initialized with sample data."

def execute_sql_query(query: str) -> List[Dict[str, Any]]:
    """
    Execute an SQL query and return the results as a list of dictionaries
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        # Set row_factory to sqlite3.Row to access columns by name
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(query)
        
        # Check if this is a SELECT query
        if query.strip().upper().startswith("SELECT"):
            # Fetch all rows and convert to list of dictionaries
            rows = cursor.fetchall()
            result = [{k: row[k] for k in row.keys()} for row in rows]
        else:
            # For non-SELECT queries, return affected row count
            result = [{"affected_rows": cursor.rowcount}]
            conn.commit()
            
        conn.close()
        return result
    
    except sqlite3.Error as e:
        return [{"error": str(e)}]
    
def get_table_schema() -> Dict[str, List[Dict[str, str]]]:
    """
    Get the schema of all tables in the database
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        schema = {}
        
        for table in tables:
            table_name = table[0]
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            schema[table_name] = [
                {
                    "name": col[1],
                    "type": col[2],
                    "notnull": bool(col[3]),
                    "pk": bool(col[5])
                }
                for col in columns
            ]
        
        conn.close()
        return schema
    
    except sqlite3.Error as e:
        return {"error": str(e)}

# Function to be used as a tool in the LangGraph agent
def text_to_sql(sql_query: str) -> Dict[str, Any]:
    """
    Execute a SQL query against the database
    
    Args:
        sql_query: The SQL query to execute
        
    Returns:
        Dictionary with SQL query and results
    """
    # Make sure the database exists
    if not os.path.exists(DB_PATH):
        init_database()
    
    # Execute the SQL query
    try:
        results = execute_sql_query(sql_query)
        return {
            "query": sql_query,
            "results": results
        }
    except Exception as e:
        return {
            "query": sql_query,
            "results": [{"error": str(e)}]
        }

def get_database_info() -> Dict[str, Any]:
    """
    Get information about the database schema to help with query construction
    
    Returns:
        Dictionary with database schema and sample data
    """
    # Make sure the database exists
    if not os.path.exists(DB_PATH):
        init_database()
    
    # Get the database schema
    schema = get_table_schema()
    
    # Get sample data for each table (first 3 rows)
    sample_data = {}
    for table_name in schema.keys():
        if isinstance(table_name, str):  # Skip any error entries
            try:
                sample_data[table_name] = execute_sql_query(f"SELECT * FROM {table_name} LIMIT 3")
            except:
                pass
    
    return {
        "schema": schema,
        "sample_data": sample_data
    }

# Script to create the database when run directly
if __name__ == "__main__":
    print(init_database())
    print("Database created with sample data.")