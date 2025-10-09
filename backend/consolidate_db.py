import sqlite3
import os
import json
from datetime import datetime

def consolidate_databases():
    """Consolidate all database files into app.db"""
    
    # Database files to check
    db_files = ['app.db', 'polls.db', 'database.db']
    target_db = 'app.db'
    
    print("=== Database Consolidation ===")
    
    # Check what's in each database
    all_polls = []
    all_responses = []
    
    for db_file in db_files:
        if os.path.exists(db_file):
            print(f"\nChecking {db_file}...")
            try:
                conn = sqlite3.connect(db_file)
                cursor = conn.cursor()
                
                # Check if polls table exists
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='polls';")
                if cursor.fetchone():
                    cursor.execute("SELECT * FROM polls")
                    polls = cursor.fetchall()
                    print(f"  Found {len(polls)} polls")
                    
                    # Get column names
                    cursor.execute("PRAGMA table_info(polls)")
                    poll_columns = [col[1] for col in cursor.fetchall()]
                    print(f"  Poll columns: {poll_columns}")
                    
                    for poll in polls:
                        poll_dict = dict(zip(poll_columns, poll))
                        all_polls.append(poll_dict)
                        print(f"    Poll: {poll_dict}")
                
                # Check if responses table exists
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='responses';")
                if cursor.fetchone():
                    cursor.execute("SELECT * FROM responses")
                    responses = cursor.fetchall()
                    print(f"  Found {len(responses)} responses")
                    
                    # Get column names
                    cursor.execute("PRAGMA table_info(responses)")
                    response_columns = [col[1] for col in cursor.fetchall()]
                    print(f"  Response columns: {response_columns}")
                    
                    for response in responses:
                        response_dict = dict(zip(response_columns, response))
                        all_responses.append(response_dict)
                        print(f"    Response: {response_dict}")
                
                conn.close()
                
            except Exception as e:
                print(f"  Error reading {db_file}: {e}")
    
    # Remove duplicate polls based on topic and options
    unique_polls = []
    seen_polls = set()
    
    for poll in all_polls:
        # Create a unique key based on topic and options
        options_str = str(poll.get('options', ''))
        key = (poll.get('topic', ''), options_str)
        
        if key not in seen_polls:
            seen_polls.add(key)
            unique_polls.append(poll)
    
    print(f"\nConsolidated to {len(unique_polls)} unique polls")
    
    # Create the consolidated database
    if os.path.exists(target_db):
        backup_name = f"{target_db}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        os.rename(target_db, backup_name)
        print(f"Backed up existing {target_db} to {backup_name}")
    
    # Create new database with proper schema
    conn = sqlite3.connect(target_db)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS polls (
            id INTEGER PRIMARY KEY,
            topic VARCHAR NOT NULL,
            options JSON NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY,
            poll_id INTEGER NOT NULL,
            selected_option VARCHAR NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (poll_id) REFERENCES polls (id)
        )
    """)
    
    # Insert unique polls
    for poll in unique_polls:
        # Handle options field - ensure it's properly formatted
        options = poll.get('options', [])
        if isinstance(options, str):
            try:
                # Try to parse as JSON
                options = json.loads(options)
            except:
                # If it fails, split by comma
                options = [opt.strip() for opt in options.split(',')]
        
        cursor.execute("""
            INSERT INTO polls (topic, options, created_at, updated_at)
            VALUES (?, ?, ?, ?)
        """, (
            poll.get('topic', ''),
            json.dumps(options),
            poll.get('created_at', datetime.now().isoformat()),
            poll.get('updated_at', datetime.now().isoformat())
        ))
    
    # Insert responses (filter out duplicates and invalid poll_ids)
    poll_ids = [row[0] for row in cursor.execute("SELECT id FROM polls").fetchall()]
    
    for response in all_responses:
        poll_id = response.get('poll_id')
        if poll_id and poll_id in poll_ids:
            cursor.execute("""
                INSERT INTO responses (poll_id, selected_option, created_at)
                VALUES (?, ?, ?)
            """, (
                poll_id,
                response.get('selected_option', ''),
                response.get('created_at', datetime.now().isoformat())
            ))
    
    conn.commit()
    conn.close()
    
    print(f"\nConsolidated database created: {target_db}")
    
    # Verify the consolidated database
    print("\n=== Verification ===")
    conn = sqlite3.connect(target_db)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM polls")
    poll_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM responses")
    response_count = cursor.fetchone()[0]
    
    print(f"Final database contains: {poll_count} polls, {response_count} responses")
    
    conn.close()

if __name__ == "__main__":
    consolidate_databases()