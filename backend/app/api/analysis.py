from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.database.database import get_db  # Fixed import path
from app.services.analysis_service import (
    AnalysisService,
    analyze_poll_results,
    generate_summary_report,
    calculate_poll_statistics,
    generate_poll_recommendations
)
from pydantic import BaseModel

router = APIRouter()

# Pydantic models for response schemas
class AnalysisResult(BaseModel):
    poll_id: int
    analysis: Dict[str, Any]
    statistics: Dict[str, Any]
    recommendations: List[str]

class PollAnalysis(BaseModel):
    poll_id: int
    results: Dict[str, Any]
    insights: List[str]

class SummaryReport(BaseModel):
    summary: str
    statistics: Dict[str, Any]
    trends: List[str]

@router.post("/analyze/{poll_id}", response_model=AnalysisResult)
async def analyze_poll(poll_id: int, db: Session = Depends(get_db)):
    """Get comprehensive analysis for a specific poll"""
    try:
        analysis_service = AnalysisService(db)
        result = analysis_service.get_poll_insights(poll_id)
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analyze/{poll_id}/basic", response_model=PollAnalysis)
async def get_basic_analysis(poll_id: int, db: Session = Depends(get_db)):
    """Get basic analysis for a specific poll"""
    try:
        analysis_service = AnalysisService(db)
        result = analysis_service.analyze_poll_results(poll_id)
        
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/summary", response_model=SummaryReport)
async def get_summary_report(db: Session = Depends(get_db)):
    """Get summary report for all polls"""
    try:
        from app.models.poll import Poll
        from app.models.response import Response as PollResponse
        
        # Get all polls with their response counts
        polls = db.query(Poll).all()
        polls_data = []
        
        for poll in polls:
            responses = db.query(PollResponse).filter(PollResponse.poll_id == poll.id).all()
            poll_data = {
                "poll_id": poll.id,
                "topic": poll.question,
                "total_votes": len(responses),
                "vote_counts": {},
                "options": [option.strip() for option in poll.options.split(',') if option.strip()]
            }
            
            # Aggregate vote counts
            for response in responses:
                option = response.selected_option
                if option in poll_data["vote_counts"]:
                    poll_data["vote_counts"][option] += 1
                else:
                    poll_data["vote_counts"][option] = 1
            
            polls_data.append(poll_data)
        
        result = generate_summary_report(polls_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/poll/{poll_id}/statistics", response_model=Dict[str, Any])
async def get_poll_statistics(poll_id: int, db: Session = Depends(get_db)):
    """Get detailed statistics for a specific poll"""
    try:
        from app.models.poll import Poll
        from app.models.response import Response as PollResponse
        
        poll = db.query(Poll).filter(Poll.id == poll_id).first()
        if not poll:
            raise HTTPException(status_code=404, detail="Poll not found")
        
        responses = db.query(PollResponse).filter(PollResponse.poll_id == poll_id).all()
        
        # Build poll data
        vote_counts = {}
        for response in responses:
            option = response.selected_option
            if option in vote_counts:
                vote_counts[option] += 1
            else:
                vote_counts[option] = 1
        
        poll_data = {
            "poll_id": poll_id,
            "total_votes": len(responses),
            "vote_counts": vote_counts,
            "options": [option.strip() for option in poll.options.split(',') if option.strip()]
        }
        
        result = calculate_poll_statistics(poll_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/poll/{poll_id}/recommendations", response_model=List[str])
async def get_poll_recommendations(poll_id: int, db: Session = Depends(get_db)):
    """Get recommendations for improving poll performance"""
    try:
        from app.models.poll import Poll
        from app.models.response import Response as PollResponse
        
        poll = db.query(Poll).filter(Poll.id == poll_id).first()
        if not poll:
            raise HTTPException(status_code=404, detail="Poll not found")
        
        responses = db.query(PollResponse).filter(PollResponse.poll_id == poll_id).all()
        
        # Build poll data
        vote_counts = {}
        for response in responses:
            option = response.selected_option
            if option in vote_counts:
                vote_counts[option] += 1
            else:
                vote_counts[option] = 1
        
        poll_data = {
            "poll_id": poll_id,
            "total_votes": len(responses),
            "vote_counts": vote_counts,
            "options": [option.strip() for option in poll.options.split(',') if option.strip()]
        }
        
        result = generate_poll_recommendations(poll_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))