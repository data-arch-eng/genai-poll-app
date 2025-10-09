from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.poll import Poll
from app.models.response import Response
import csv
import json
from io import StringIO
from datetime import datetime

router = APIRouter()

@router.get("/poll/{poll_id}/export")
async def export_poll_data(poll_id: int, format: str = "csv", db: Session = Depends(get_db)):
    """Export poll data in various formats"""
    try:
        # Get poll data
        poll = db.query(Poll).filter(Poll.id == poll_id).first()
        if not poll:
            raise HTTPException(status_code=404, detail="Poll not found")
        
        votes = db.query(Response).filter(Response.poll_id == poll_id).all()
        
        if format.lower() == "csv":
            output = StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow(["Poll ID", "Topic", "Option", "Timestamp", "Vote ID"])
            
            # Write data
            for vote in votes:
                writer.writerow([
                    poll.id,
                    poll.topic,
                    vote.selected_option,
                    vote.created_at.isoformat() if vote.created_at else "",
                    vote.id
                ])
            
            output.seek(0)
            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename=poll_{poll_id}_data.csv"}
            )
        
        elif format.lower() == "json":
            # Get options list
            options_list = poll.options if isinstance(poll.options, list) else json.loads(poll.options)
            
            data = {
                "poll": {
                    "id": poll.id,
                    "topic": poll.topic,
                    "options": options_list,
                    "created_at": poll.created_at.isoformat() if poll.created_at else None
                },
                "votes": [
                    {
                        "id": vote.id,
                        "option": vote.selected_option,
                        "timestamp": vote.created_at.isoformat() if vote.created_at else None
                    }
                    for vote in votes
                ],
                "export_info": {
                    "exported_at": datetime.now().isoformat(),
                    "total_votes": len(votes)
                }
            }
            
            return StreamingResponse(
                iter([json.dumps(data, indent=2)]),
                media_type="application/json",
                headers={"Content-Disposition": f"attachment; filename=poll_{poll_id}_data.json"}
            )
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported format. Use 'csv' or 'json'")
    
    except Exception as e:
        print(f"Error exporting poll data: {e}")
        raise HTTPException(status_code=500, detail=f"Export error: {str(e)}")

@router.get("/all-polls")
async def export_all_polls(format: str = "csv", db: Session = Depends(get_db)):
    """Export all polls and their data"""
    try:
        polls = db.query(Poll).all()
        
        if format.lower() == "csv":
            output = StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow(["Poll ID", "Topic", "Options", "Created At", "Vote Count"])
            
            # Write data
            for poll in polls:
                vote_count = db.query(Response).filter(Response.poll_id == poll.id).count()
                options_str = json.dumps(poll.options) if isinstance(poll.options, list) else poll.options
                
                writer.writerow([
                    poll.id,
                    poll.topic,
                    options_str,
                    poll.created_at.isoformat() if poll.created_at else "",
                    vote_count
                ])
            
            output.seek(0)
            return StreamingResponse(
                iter([output.getvalue()]),
                media_type="text/csv",
                headers={"Content-Disposition": "attachment; filename=all_polls_data.csv"}
            )
        
        elif format.lower() == "json":
            all_data = []
            
            for poll in polls:
                votes = db.query(Response).filter(Response.poll_id == poll.id).all()
                options_list = poll.options if isinstance(poll.options, list) else json.loads(poll.options)
                
                poll_data = {
                    "poll": {
                        "id": poll.id,
                        "topic": poll.topic,
                        "options": options_list,
                        "created_at": poll.created_at.isoformat() if poll.created_at else None
                    },
                    "votes": [
                        {
                            "id": vote.id,
                            "option": vote.selected_option,
                            "timestamp": vote.created_at.isoformat() if vote.created_at else None
                        }
                        for vote in votes
                    ],
                    "vote_count": len(votes)
                }
                all_data.append(poll_data)
            
            export_data = {
                "polls": all_data,
                "export_info": {
                    "exported_at": datetime.now().isoformat(),
                    "total_polls": len(polls),
                    "total_votes": sum(len(poll["votes"]) for poll in all_data)
                }
            }
            
            return StreamingResponse(
                iter([json.dumps(export_data, indent=2)]),
                media_type="application/json",
                headers={"Content-Disposition": "attachment; filename=all_polls_data.json"}
            )
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported format. Use 'csv' or 'json'")
    
    except Exception as e:
        print(f"Error exporting all polls: {e}")
        raise HTTPException(status_code=500, detail=f"Export error: {str(e)}")