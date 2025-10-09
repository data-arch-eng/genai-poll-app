import sqlite3
import json

def fix_options():
    """Fix the double-encoded JSON options"""
    
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()
    
    print("=== Fixing Options Encoding ===")
    
    # Get all polls
    cursor.execute("SELECT id, topic, options FROM polls")
    polls = cursor.fetchall()
    
    for poll_id, topic, options in polls:
        print(f"\nPoll {poll_id}: {topic}")
        print(f"Current options: {options}")
        
        try:
            # Check if it's double-encoded
            if isinstance(options, str) and options.startswith('"['):
                # It's double-encoded - decode twice
                first_decode = json.loads(options)
                second_decode = json.loads(first_decode)
                
                # Re-encode properly
                correct_json = json.dumps(second_decode)
                
                print(f"Fixed options: {correct_json}")
                
                # Update the database
                cursor.execute("UPDATE polls SET options = ? WHERE id = ?", (correct_json, poll_id))
                print("✅ Updated!")
                
            else:
                print("Options appear to be correctly formatted")
                
        except Exception as e:
            print(f"Error fixing poll {poll_id}: {e}")
    
    conn.commit()
    conn.close()
    print("\n✅ Fix complete!")

if __name__ == "__main__":
    fix_options()