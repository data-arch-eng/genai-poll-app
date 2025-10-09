import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.database import SQLALCHEMY_DATABASE_URL
from app.models.poll import Poll
from app.models.response import Response

# Create engine and session
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_poll_operations():
    db = SessionLocal()
    
    try:
        # Test fetching all polls
        print("Fetching all polls...")
        polls = db.query(Poll).all()
        print(f"Found {len(polls)} polls")
        
        for poll in polls:
            print(f"Poll {poll.id}:")
            print(f"  Topic: {poll.topic}")
            print(f"  Options type: {type(poll.options)}")
            print(f"  Options value: {poll.options}")
            
            # Try to process options
            try:
                if isinstance(poll.options, str):
                    options_list = json.loads(poll.options)
                elif isinstance(poll.options, list):
                    options_list = poll.options
                else:
                    options_list = [str(poll.options)]
                
                print(f"  Processed options: {options_list}")
                
                # Count votes for this poll
                vote_count = db.query(Response).filter(Response.poll_id == poll.id).count()
                print(f"  Vote count: {vote_count}")
                
                # Show actual votes
                votes = db.query(Response).filter(Response.poll_id == poll.id).all()
                for vote in votes:
                    print(f"    Vote: {vote.selected_option} (ID: {vote.id})")
                
            except Exception as e:
                print(f"  Error processing poll {poll.id}: {e}")
            
            print()
        
        # Test creating a simple poll
        print("Testing poll creation...")
        test_poll = Poll(
            topic="Test Poll",
            options=["Option 1", "Option 2", "Option 3"]
        )
        
        db.add(test_poll)
        db.commit()
        db.refresh(test_poll)
        
        print(f"Created test poll with ID: {test_poll.id}")
        print(f"Options stored as: {test_poll.options} (type: {type(test_poll.options)})")
        
        # Clean up test poll
        db.delete(test_poll)
        db.commit()
        print("Test poll deleted")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_poll_operations()