from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.poll import Poll
from app.models.response import Response
from app.services.chat_service import ChatService
from typing import Optional, List
import json

router = APIRouter()

# Global chat service instance
chat_service = ChatService()

class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = "general"

class ChatResponse(BaseModel):
    response: str
    suggestions: list = []
    context: str = "general"
    status: str = "success"
    model_used: str = "unknown"

class ModelChangeRequest(BaseModel):
    model_name: str

@router.post("/", response_model=ChatResponse)
async def chat_with_assistant(request: ChatRequest, db: Session = Depends(get_db)):
    """Enhanced chat endpoint with poll data access"""
    try:
        if not request.message or not request.message.strip():
            raise HTTPException(status_code=400, detail="Message cannot be empty")
        
        message = request.message.strip()
        context = request.context or "general"
        
        # If analytics context or poll-related question, enhance with poll data
        if context == "analytics" or any(keyword in message.lower() for keyword in ['poll', 'vote', 'result', 'analytic', 'data']):
            # Fetch poll data from database
            polls = db.query(Poll).all()
            poll_data = []
            total_votes = 0
            
            for poll in polls:
                responses = db.query(Response).filter(Response.poll_id == poll.id).all()
                vote_count = len(responses)
                total_votes += vote_count
                
                # Count votes per option
                vote_counts = {}
                for response in responses:
                    option = response.selected_option
                    vote_counts[option] = vote_counts.get(option, 0) + 1
                
                poll_data.append({
                    "id": poll.id,
                    "topic": poll.topic,
                    "options": poll.options if isinstance(poll.options, list) else json.loads(poll.options),
                    "total_votes": vote_count,
                    "vote_breakdown": vote_counts,
                    "created_at": poll.created_at.isoformat() if poll.created_at else None
                })
            
            # Enhance message with poll data
            if poll_data:
                data_summary = f"""
CURRENT POLL DATA:
- Total Polls: {len(poll_data)}
- Total Votes: {total_votes}
- Average Votes per Poll: {total_votes/len(poll_data):.1f}

POLL DETAILS:
"""
                for poll in poll_data:
                    data_summary += f"\n• Poll #{poll['id']}: {poll['topic']}"
                    data_summary += f"\n  Options: {', '.join(poll['options'])}"
                    data_summary += f"\n  Total Votes: {poll['total_votes']}"
                    if poll['vote_breakdown']:
                        data_summary += f"\n  Vote Breakdown: {poll['vote_breakdown']}"
                    data_summary += f"\n  Created: {poll['created_at'][:10] if poll['created_at'] else 'Unknown'}\n"
                
                enhanced_message = f"{data_summary}\n\nUser Question: {message}"
                context = "analytics"
            else:
                enhanced_message = f"No polls have been created yet in this app.\n\nUser Question: {message}"
        else:
            enhanced_message = message
        
        # Get enhanced response
        result = await chat_service.chat(
            message=enhanced_message,
            context=context
        )
        
        return ChatResponse(
            response=result["response"],
            suggestions=result.get("suggestions", []),
            context=result.get("context", context),
            status=result.get("status", "success"),
            model_used=result.get("model_used", "unknown")
        )
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        
        # Return helpful error response
        error_suggestions = [
            "How do I create a good poll?",
            "What makes polls effective?",
            "How can I analyze poll results?",
            "What are polling best practices?"
        ]
        
        return ChatResponse(
            response="I'm having trouble right now, but I'm here to help with polling questions! Try asking about creating polls, analyzing results, or app features.",
            suggestions=error_suggestions,
            context=request.context or "general",
            status="error",
            model_used="error_fallback"
        )

@router.post("/analytics-insights")
async def get_analytics_insights(db: Session = Depends(get_db)):
    """Get AI insights with actual poll data"""
    try:
        # Fetch actual poll data
        polls = db.query(Poll).all()
        poll_data = []
        total_votes = 0
        
        for poll in polls:
            responses = db.query(Response).filter(Response.poll_id == poll.id).all()
            vote_count = len(responses)
            total_votes += vote_count
            
            # Count votes per option
            vote_counts = {}
            for response in responses:
                option = response.selected_option
                vote_counts[option] = vote_counts.get(option, 0) + 1
            
            poll_data.append({
                "id": poll.id,
                "topic": poll.topic,
                "options": poll.options if isinstance(poll.options, list) else json.loads(poll.options),
                "total_votes": vote_count,
                "vote_breakdown": vote_counts,
                "created_at": poll.created_at.isoformat() if poll.created_at else None
            })
        
        if not poll_data:
            return {
                "response": "📊 No polls have been created yet! Create some polls first to get meaningful insights about voting patterns and engagement.",
                "suggestions": [
                    "How do I create engaging polls?",
                    "What makes a good poll question?",
                    "How can I get more votes?",
                    "What poll topics work best?"
                ],
                "status": "no_data"
            }
        
        # Create detailed analysis prompt
        analysis_prompt = f"""Analyze these poll results and provide insights:

POLL SUMMARY:
- Total Polls: {len(poll_data)}
- Total Votes: {total_votes}
- Average Votes per Poll: {total_votes/len(poll_data):.1f}

DETAILED POLL DATA:
"""
        
        for poll in poll_data:
            analysis_prompt += f"\nPoll #{poll['id']}: {poll['topic']}"
            analysis_prompt += f"\n- Options: {', '.join(poll['options'])}"
            analysis_prompt += f"\n- Total Votes: {poll['total_votes']}"
            if poll['vote_breakdown']:
                analysis_prompt += f"\n- Vote Distribution: {poll['vote_breakdown']}"
                # Calculate percentages
                if poll['total_votes'] > 0:
                    percentages = {option: (count/poll['total_votes']*100) for option, count in poll['vote_breakdown'].items()}
                    analysis_prompt += f"\n- Percentages: {percentages}"
            analysis_prompt += f"\n- Created: {poll['created_at'][:10] if poll['created_at'] else 'Unknown'}\n"
        
        analysis_prompt += """

Please provide insights about:
1. Most popular polls and why they're successful
2. Voting patterns and engagement trends
3. Poll performance analysis
4. Recommendations for improvement
5. Any interesting findings or patterns

Keep the response concise but informative."""
        
        result = await chat_service.chat(analysis_prompt, "analytics")
        
        return {
            "response": result["response"],
            "suggestions": result.get("suggestions", []),
            "status": result.get("status", "success"),
            "poll_count": len(poll_data),
            "total_votes": total_votes
        }
        
    except Exception as e:
        print(f"Error getting analytics insights: {e}")
        return {
            "response": "I'm having trouble analyzing the poll data right now. Please try again later or check if the database is accessible.",
            "suggestions": [
                "How do I create better polls?",
                "What are good poll practices?",
                "How can I increase engagement?",
                "What poll topics work well?"
            ],
            "status": "error",
            "error": str(e)
        }

@router.get("/models")
async def get_available_models():
    """Get available Ollama models"""
    try:
        model_info = chat_service.get_model_info()
        return {
            "current_model": model_info["current_model"],
            "available_models": model_info["available_models"],
            "ollama_running": model_info["ollama_running"],
            "llm_initialized": model_info["llm_initialized"]
        }
    except Exception as e:
        return {
            "current_model": "unknown",
            "available_models": [],
            "ollama_running": False,
            "llm_initialized": False,
            "error": str(e)
        }

@router.post("/models/change")
async def change_model(request: ModelChangeRequest):
    """Change the current Ollama model"""
    try:
        success = chat_service.change_model(request.model_name)
        if success:
            return {
                "success": True,
                "message": f"Successfully changed to model: {request.model_name}",
                "current_model": request.model_name
            }
        else:
            return {
                "success": False,
                "message": f"Failed to change to model: {request.model_name}",
                "current_model": chat_service.model_name
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"Error changing model: {str(e)}",
            "current_model": chat_service.model_name
        }

@router.get("/health")
async def chat_health_check():
    """Health check for chat service"""
    try:
        model_info = chat_service.get_model_info()
        
        # Test with a simple message
        if model_info["llm_initialized"]:
            test_result = await chat_service.chat("Hello", "general")
            test_status = test_result.get("status", "unknown")
        else:
            test_status = "llm_not_initialized"
        
        return {
            "status": "healthy" if model_info["ollama_running"] else "degraded",
            "service": "chat",
            "ollama_running": model_info["ollama_running"],
            "llm_initialized": model_info["llm_initialized"],
            "current_model": model_info["current_model"],
            "test_status": test_status
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "chat",
            "error": str(e)
        }