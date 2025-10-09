import sqlite3
import json

def fix_options_encoding():
    """Fix the double-encoded JSON in the options field"""
    
    conn = sqlite3.connect('app.db')
    cursor = conn.cursor()
    
    print("=== Fixing Options Encoding ===")
    
    # Get all polls
    cursor.execute("SELECT id, topic, options FROM polls")
    polls = cursor.fetchall()
    
    for poll_id, topic, options in polls:
        print(f"\nPoll {poll_id}: {topic}")
        print(f"Original options: {options}")
        print(f"Options type: {type(options)}")
        
        try:
            # The options field is double-encoded JSON
            # First decode: JSON string -> string
            if isinstance(options, str):
                first_decode = json.loads(options)
                print(f"First decode: {first_decode}")
                
                # Second decode: string -> list
                if isinstance(first_decode, str):
                    second_decode = json.loads(first_decode)
                    print(f"Second decode: {second_decode}")
                    
                    # Now store it properly as a JSON array
                    correct_json = json.dumps(second_decode)
                    print(f"Correct JSON: {correct_json}")
                    
                    # Update the database
                    cursor.execute("UPDATE polls SET options = ? WHERE id = ?", (correct_json, poll_id))
                    print("✅ Fixed!")
                else:
                    print("Options already properly formatted")
            else:
                print("Options is not a string - might be already fixed")
                
        except Exception as e:
            print(f"Error fixing poll {poll_id}: {e}")
    
    conn.commit()
    
    # Verify the fix
    print("\n=== Verification ===")
    cursor.execute("SELECT id, topic, options FROM polls")
    polls = cursor.fetchall()
    
    for poll_id, topic, options in polls:
        print(f"\nPoll {poll_id}: {topic}")
        print(f"Fixed options: {options}")
        
        try:
            # Should be able to parse as JSON directly now
            parsed_options = json.loads(options)
            print(f"Parsed as: {parsed_options}")
            print(f"Type: {type(parsed_options)}")
            print("✅ Options properly formatted!")
        except Exception as e:
            print(f"❌ Still has issues: {e}")
    
    conn.close()

if __name__ == "__main__":
    fix_options_encoding()