from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.database import get_db
from app.models.poll import Poll
from app.models.response import Response
from app.websockets.poll_updates import poll_manager
from pydantic import BaseModel
import json

router = APIRouter()

# Pydantic models
class PollCreate(BaseModel):
    topic: str
    options: List[str]

class PollResponse(BaseModel):
    id: int
    topic: str
    options: List[str]
    vote_count: int = 0
    
    class Config:
        from_attributes = True

class VoteRequest(BaseModel):
    option: str

class VoteResponse(BaseModel):
    message: str
    poll_id: int
    option: str
    total_votes: int

# Add suggest-options endpoint
@router.post("/suggest-options")
async def suggest_poll_options(request: dict, db: Session = Depends(get_db)):
    """AI-powered poll option suggestions"""
    try:
        topic = request.get("topic", "")
        if not topic:
            raise HTTPException(status_code=400, detail="Topic is required")
        
        # Try to use AI service
        try:
            from app.services.chat_service import ChatService
            chat_service = ChatService()
            options = await chat_service.generate_poll_options(topic)
            return {
                "topic": topic,
                "suggested_options": options,
                "source": "ai"
            }
        except Exception as e:
            print(f"AI service error: {e}")
            # Fallback to template-based suggestions
            fallback_options = get_fallback_suggestions(topic)
            return {
                "topic": topic,
                "suggested_options": fallback_options,
                "source": "fallback"
            }
    except Exception as e:
        print(f"Error in suggest-options: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def get_fallback_suggestions(topic: str) -> List[str]:
    """Generate fallback suggestions based on topic keywords"""
    topic_lower = topic.lower()
    
    if any(word in topic_lower for word in ["rate", "rating", "quality", "service"]):
        return ["Excellent", "Good", "Fair", "Poor"]
    elif any(word in topic_lower for word in ["agree", "opinion", "think"]):
        return ["Strongly Agree", "Agree", "Neutral", "Disagree", "Strongly Disagree"]
    elif any(word in topic_lower for word in ["choose", "prefer", "favorite", "best"]):
        return ["Option A", "Option B", "Option C", "Option D"]
    elif any(word in topic_lower for word in ["yes", "no", "should", "would"]):
        return ["Yes", "No", "Maybe", "Not Sure"]
    elif any(word in topic_lower for word in ["how often", "frequency", "usually"]):
        return ["Daily", "Weekly", "Monthly", "Rarely", "Never"]
    else:
        return ["Very Satisfied", "Satisfied", "Neutral", "Dissatisfied", "Very Dissatisfied"]

@router.get("/", response_model=List[PollResponse])
async def get_polls(db: Session = Depends(get_db)):
    """Get all polls with vote counts"""
    try:
        polls = db.query(Poll).all()
        poll_responses = []
        
        for poll in polls:
            try:
                # Count total votes for this poll
                vote_count = db.query(Response).filter(Response.poll_id == poll.id).count()
                
                # Options should be stored as a list, but handle string format too
                if isinstance(poll.options, list):
                    options_list = poll.options
                else:
                    # Handle JSON string format
                    options_list = json.loads(poll.options) if isinstance(poll.options, str) else []
                
                poll_data = {
                    "id": poll.id,
                    "topic": poll.topic,
                    "options": options_list,
                    "vote_count": vote_count
                }
                poll_responses.append(poll_data)
                
            except Exception as e:
                print(f"Error processing poll {poll.id}: {e}")
                continue
        
        print(f"Returning {len(poll_responses)} polls")
        return poll_responses
        
    except Exception as e:
        print(f"Error in get_polls: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching polls: {str(e)}")

@router.post("/", response_model=PollResponse)
async def create_poll(poll: PollCreate, db: Session = Depends(get_db)):
    """Create a new poll"""
    try:
        # Validate input
        if not poll.topic.strip():
            raise HTTPException(status_code=400, detail="Poll topic cannot be empty")
        
        if len(poll.options) < 2:
            raise HTTPException(status_code=400, detail="Poll must have at least 2 options")
        
        # Clean options
        clean_options = [opt.strip() for opt in poll.options if opt.strip()]
        if len(clean_options) < 2:
            raise HTTPException(status_code=400, detail="Poll must have at least 2 valid options")
        
        print(f"Creating poll with topic: {poll.topic}")
        print(f"Options: {clean_options}")
        
        # Create new poll - store options as list
        db_poll = Poll(
            topic=poll.topic.strip(),
            options=clean_options
        )
        
        db.add(db_poll)
        db.commit()
        db.refresh(db_poll)
        
        print(f"Poll created successfully with ID: {db_poll.id}")
        
        # Broadcast new poll via WebSocket
        poll_data = {
            "id": db_poll.id,
            "topic": db_poll.topic,
            "options": clean_options,
            "vote_count": 0
        }
        
        await poll_manager.broadcast_new_poll(poll_data)
        
        return poll_data
        
    except Exception as e:
        db.rollback()
        print(f"Error creating poll: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating poll: {str(e)}")

@router.post("/{poll_id}/vote/", response_model=VoteResponse)
async def vote_on_poll(poll_id: int, vote: VoteRequest, db: Session = Depends(get_db)):
    """Vote on a poll"""
    try:
        # Check if poll exists
        poll = db.query(Poll).filter(Poll.id == poll_id).first()
        if not poll:
            raise HTTPException(status_code=404, detail="Poll not found")
        
        # Get options (should be a list)
        options_list = poll.options if isinstance(poll.options, list) else json.loads(poll.options)
        
        # Validate option
        if vote.option not in options_list:
            raise HTTPException(status_code=400, detail="Invalid option selected")
        
        print(f"Recording vote for poll {poll_id}, option: {vote.option}")
        
        # Create vote response
        db_response = Response(
            poll_id=poll_id,
            selected_option=vote.option
        )
        
        db.add(db_response)
        db.commit()
        
        # Get updated vote count
        total_votes = db.query(Response).filter(Response.poll_id == poll_id).count()
        
        print(f"Vote recorded successfully. Total votes: {total_votes}")
        
        # Broadcast vote update via WebSocket
        await poll_manager.broadcast_vote_update(poll_id, vote.option, total_votes)
        
        return {
            "message": "Vote recorded successfully",
            "poll_id": poll_id,
            "option": vote.option,
            "total_votes": total_votes
        }
        
    except Exception as e:
        db.rollback()
        print(f"Error voting: {e}")
        raise HTTPException(status_code=500, detail=f"Error recording vote: {str(e)}")

@router.get("/{poll_id}/results")
async def get_poll_results(poll_id: int, db: Session = Depends(get_db)):
    """Get detailed results for a specific poll"""
    try:
        # Get the poll
        poll = db.query(Poll).filter(Poll.id == poll_id).first()
        if not poll:
            raise HTTPException(status_code=404, detail="Poll not found")
        
        # Get all responses for this poll
        responses = db.query(Response).filter(Response.poll_id == poll_id).all()
        
        # Count votes per option
        vote_breakdown = {}
        for response in responses:
            option = response.selected_option
            vote_breakdown[option] = vote_breakdown.get(option, 0) + 1
        
        # Calculate percentages
        total_votes = len(responses)
        percentages = {}
        if total_votes > 0:
            for option, count in vote_breakdown.items():
                percentages[option] = round((count / total_votes) * 100, 1)
        
        return {
            "poll_id": poll_id,
            "topic": poll.topic,
            "options": poll.options if isinstance(poll.options, list) else json.loads(poll.options),
            "total_votes": total_votes,
            "vote_breakdown": vote_breakdown,
            "percentages": percentages,
            "created_at": poll.created_at.isoformat() if poll.created_at else None
        }
        
    except Exception as e:
        print(f"Error getting poll results: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving poll results")