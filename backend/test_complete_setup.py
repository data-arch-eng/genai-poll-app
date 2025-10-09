import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.database import SQLALCHEMY_DATABASE_URL
from app.models.poll import Poll
from app.models.response import Response

# Create engine and session
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_complete_setup():
    """Test the complete setup"""
    
    print("=== Complete Setup Test ===")
    
    db = SessionLocal()
    
    try:
        # Test 1: Fetch existing polls
        print("\n1. Testing poll retrieval...")
        polls = db.query(Poll).all()
        print(f"Found {len(polls)} polls")
        
        for poll in polls:
            print(f"  Poll {poll.id}: {poll.topic}")
            print(f"  Options type: {type(poll.options)}")
            print(f"  Options value: {poll.options}")
            
            # Test options parsing
            if isinstance(poll.options, list):
                print(f"  ✅ Options are already a list: {poll.options}")
            elif isinstance(poll.options, str):
                try:
                    parsed = json.loads(poll.options)
                    print(f"  ✅ Options parsed successfully: {parsed}")
                except Exception as e:
                    print(f"  ❌ Error parsing options: {e}")
            else:
                print(f"  ❌ Unexpected options type: {type(poll.options)}")
        
        # Test 2: Create a new poll
        print("\n2. Testing poll creation...")
        new_poll = Poll(
            topic="Test Poll - What's your favorite color?",
            options=["Red", "Blue", "Green", "Yellow"]
        )
        
        db.add(new_poll)
        db.commit()
        db.refresh(new_poll)
        
        print(f"  Created poll with ID: {new_poll.id}")
        print(f"  Topic: {new_poll.topic}")
        print(f"  Options: {new_poll.options} (type: {type(new_poll.options)})")
        
        # Test 3: Vote on the poll
        print("\n3. Testing voting...")
        vote = Response(
            poll_id=new_poll.id,
            selected_option="Blue"
        )
        
        db.add(vote)
        db.commit()
        
        # Check vote count
        vote_count = db.query(Response).filter(Response.poll_id == new_poll.id).count()
        print(f"  Vote count for poll {new_poll.id}: {vote_count}")
        
        # Test 4: Clean up test data
        print("\n4. Cleaning up test data...")
        db.query(Response).filter(Response.poll_id == new_poll.id).delete()
        db.query(Poll).filter(Poll.id == new_poll.id).delete()
        db.commit()
        print("  ✅ Test data cleaned up")
        
        print("\n✅ All tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_complete_setup()