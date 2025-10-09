from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.database.database import get_db
from app.models.poll import Poll
from app.models.response import Response
from datetime import datetime, timedelta
import json

router = APIRouter()

@router.get("/dashboard")
async def get_analytics_dashboard(db: Session = Depends(get_db)):
    """Get comprehensive analytics dashboard data"""
    try:
        # Basic stats
        total_polls = db.query(Poll).count()
        total_votes = db.query(Response).count()
        
        # Recent activity (last 7 days)
        week_ago = datetime.now() - timedelta(days=7)
        recent_polls = db.query(Poll).filter(Poll.created_at >= week_ago).count()
        recent_votes = db.query(Response).filter(Response.created_at >= week_ago).count()
        
        # Most popular polls
        popular_polls = []
        polls = db.query(Poll).all()
        
        for poll in polls:
            vote_count = db.query(Response).filter(Response.poll_id == poll.id).count()
            if vote_count > 0:
                popular_polls.append({
                    "id": poll.id,
                    "topic": poll.topic,
                    "votes": vote_count,
                    "created_at": poll.created_at.isoformat() if poll.created_at else None
                })
        
        # Sort by votes descending
        popular_polls.sort(key=lambda x: x["votes"], reverse=True)
        
        # Engagement metrics
        avg_votes_per_poll = total_votes / total_polls if total_polls > 0 else 0
        
        # Response distribution
        response_distribution = {}
        responses = db.query(Response).all()
        for response in responses:
            option = response.selected_option
            response_distribution[option] = response_distribution.get(option, 0) + 1
        
        # Daily vote trends (last 7 days)
        daily_votes = []
        for i in range(7):
            date = datetime.now() - timedelta(days=i)
            start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)
            
            votes_count = db.query(Response).filter(
                Response.created_at >= start_of_day,
                Response.created_at <= end_of_day
            ).count()
            
            daily_votes.append({
                "date": date.strftime("%Y-%m-%d"),
                "votes": votes_count
            })
        
        return {
            "overview": {
                "total_polls": total_polls,
                "total_votes": total_votes,
                "avg_votes_per_poll": round(avg_votes_per_poll, 2),
                "recent_polls": recent_polls,
                "recent_votes": recent_votes
            },
            "popular_polls": popular_polls[:5],  # Top 5 most popular
            "response_distribution": response_distribution,
            "engagement_trends": {
                "daily_votes": daily_votes,
                "poll_creation_rate": round(recent_polls / 7, 2) if recent_polls > 0 else 0
            }
        }
    
    except Exception as e:
        print(f"Error in analytics dashboard: {e}")
        raise HTTPException(status_code=500, detail=f"Analytics error: {str(e)}")

@router.get("/poll/{poll_id}/detailed")
async def get_poll_detailed_analytics(poll_id: int, db: Session = Depends(get_db)):
    """Get detailed analytics for a specific poll"""
    try:
        poll = db.query(Poll).filter(Poll.id == poll_id).first()
        if not poll:
            raise HTTPException(status_code=404, detail="Poll not found")
        
        # Get all votes
        votes = db.query(Response).filter(Response.poll_id == poll_id).all()
        
        # Count votes per option
        vote_counts = {}
        for vote in votes:
            option = vote.selected_option
            vote_counts[option] = vote_counts.get(option, 0) + 1
        
        # Get options list
        options_list = poll.options if isinstance(poll.options, list) else json.loads(poll.options)
        
        # Include all options (even those with 0 votes)
        for option in options_list:
            if option not in vote_counts:
                vote_counts[option] = 0
        
        # Calculate percentages
        total_votes = len(votes)
        vote_percentages = {}
        if total_votes > 0:
            for option, count in vote_counts.items():
                vote_percentages[option] = round((count / total_votes) * 100, 2)
        
        # Vote timeline (last 24 hours)
        vote_timeline = []
        for i in range(24):
            hour_ago = datetime.now() - timedelta(hours=i)
            start_hour = hour_ago.replace(minute=0, second=0, microsecond=0)
            end_hour = hour_ago.replace(minute=59, second=59, microsecond=999999)
            
            hourly_votes = db.query(Response).filter(
                Response.poll_id == poll_id,
                Response.created_at >= start_hour,
                Response.created_at <= end_hour
            ).count()
            
            vote_timeline.append({
                "hour": hour_ago.strftime("%H:00"),
                "votes": hourly_votes
            })
        
        return {
            "poll": {
                "id": poll.id,
                "topic": poll.topic,
                "options": options_list,
                "created_at": poll.created_at.isoformat() if poll.created_at else None
            },
            "vote_counts": vote_counts,
            "vote_percentages": vote_percentages,
            "total_votes": total_votes,
            "vote_timeline": vote_timeline
        }
    
    except Exception as e:
        print(f"Error in poll detailed analytics: {e}")
        raise HTTPException(status_code=500, detail=f"Analytics error: {str(e)}")