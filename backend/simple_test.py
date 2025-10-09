import sqlite3
import json

def test_database_directly():
    """Test database operations directly without imports"""
    
    print("=== Direct Database Test ===")
    
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()
    
    try:
        # Check current polls
        cursor.execute("SELECT id, topic, options FROM polls")
        polls = cursor.fetchall()
        
        print(f"Found {len(polls)} polls:")
        for poll_id, topic, options in polls:
            print(f"  Poll {poll_id}: {topic}")
            print(f"  Options: {options}")
            
            # Try to parse options
            try:
                if isinstance(options, str):
                    parsed = json.loads(options)
                    print(f"  Parsed options: {parsed}")
                else:
                    print(f"  Options are not a string: {type(options)}")
            except Exception as e:
                print(f"  Error parsing options: {e}")
            print()
        
        # Test creating a new poll
        print("Creating test poll...")
        test_options = ["Red", "Blue", "Green"]
        test_options_json = json.dumps(test_options)
        
        cursor.execute("""
            INSERT INTO polls (topic, options, created_at, updated_at)
            VALUES (?, ?, datetime('now'), datetime('now'))
        """, ("Test Color Poll", test_options_json))
        
        poll_id = cursor.lastrowid
        print(f"Created poll with ID: {poll_id}")
        
        # Test voting
        print("Creating test vote...")
        cursor.execute("""
            INSERT INTO responses (poll_id, selected_option, created_at)
            VALUES (?, ?, datetime('now'))
        """, (poll_id, "Blue"))
        
        print("Test vote created")
        
        # Check vote count
        cursor.execute("SELECT COUNT(*) FROM responses WHERE poll_id = ?", (poll_id,))
        vote_count = cursor.fetchone()[0]
        print(f"Vote count for poll {poll_id}: {vote_count}")
        
        # Clean up
        cursor.execute("DELETE FROM responses WHERE poll_id = ?", (poll_id,))
        cursor.execute("DELETE FROM polls WHERE id = ?", (poll_id,))
        print("Test data cleaned up")
        
        conn.commit()
        print("✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        conn.rollback()
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

if __name__ == "__main__":
    test_database_directly()