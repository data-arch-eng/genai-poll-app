from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.poll import Poll
from app.models.response import Response
import json

class AnalysisService:
    def __init__(self, db: Session):
        self.db = db

    def analyze_poll_results(self, poll_id: int) -> Dict:
        poll = self.db.query(Poll).filter(Poll.id == poll_id).first()
        if not poll:
            return {"error": "Poll not found"}

        responses = self.db.query(Response).filter(Response.poll_id == poll_id).all()
        results = self._aggregate_results(responses)

        # Generate basic insights without LangChain
        insights = self._generate_insights(results, len(responses))
        return {"poll_id": poll_id, "results": results, "insights": insights}

    def _aggregate_results(self, responses: List[Response]) -> Dict:
        results = {}
        for response in responses:
            option = response.selected_option
            if option in results:
                results[option] += 1
            else:
                results[option] = 1
        return results

    def _generate_insights(self, results: Dict, total_responses: int) -> List[str]:
        """Generate basic insights from poll results"""
        insights = []
        
        if not results:
            insights.append("No responses recorded yet")
            return insights
            
        # Find the leading option
        leading_option = max(results.items(), key=lambda x: x[1])
        leading_percentage = round((leading_option[1] / total_responses) * 100, 2)
        
        insights.append(f"'{leading_option[0]}' is leading with {leading_percentage}% of votes")
        
        if leading_percentage > 50:
            insights.append("Clear majority preference identified")
        elif leading_percentage < 35:
            insights.append("Close competition between options")
            
        if total_responses < 10:
            insights.append("Small sample size - consider promoting for more responses")
            
        return insights

    def get_poll_insights(self, poll_id: int) -> Dict:
        """Get comprehensive insights for a poll"""
        try:
            poll = self.db.query(Poll).filter(Poll.id == poll_id).first()
            if not poll:
                return {"error": "Poll not found"}
                
            responses = self.db.query(Response).filter(Response.poll_id == poll_id).all()
            
            # Build poll data structure
            poll_data = {
                "poll_id": poll_id,
                "total_votes": len(responses),
                "vote_counts": self._aggregate_results(responses),
                "options": [option.strip() for option in poll.options.split(',') if option.strip()]
            }
            
            # Use the standalone analysis functions
            analysis = analyze_poll_results(poll_data)
            statistics = calculate_poll_statistics(poll_data)
            recommendations = generate_poll_recommendations(poll_data)
            
            return {
                "poll_id": poll_id,
                "analysis": analysis,
                "statistics": statistics,
                "recommendations": recommendations
            }
            
        except Exception as e:
            return {"error": f"Error getting insights: {str(e)}"}

def analyze_poll_results(poll_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Analyze poll results and return insights
    """
    try:
        total_votes = poll_results.get('total_votes', 0)
        vote_counts = poll_results.get('vote_counts', {})
        
        if total_votes == 0:
            return {
                "analysis": "No votes recorded yet",
                "insights": [],
                "recommendations": ["Promote the poll to get more responses"]
            }
        
        # Calculate percentages
        percentages = {}
        for option, count in vote_counts.items():
            percentages[option] = round((count / total_votes) * 100, 2)
        
        # Find winner and runner-up
        sorted_options = sorted(vote_counts.items(), key=lambda x: x[1], reverse=True)
        winner = sorted_options[0] if sorted_options else ("No votes", 0)
        runner_up = sorted_options[1] if len(sorted_options) > 1 else ("No runner-up", 0)
        
        # Generate insights
        insights = []
        
        if winner[1] > total_votes * 0.5:
            insights.append(f"'{winner[0]}' is the clear winner with {percentages[winner[0]]}% of votes")
        elif winner[1] == runner_up[1]:
            insights.append(f"There's a tie between '{winner[0]}' and '{runner_up[0]}'")
        else:
            insights.append(f"'{winner[0]}' leads with {percentages[winner[0]]}% of votes")
        
        if total_votes < 10:
            insights.append("Small sample size - consider getting more responses")
        
        # Generate recommendations
        recommendations = []
        if total_votes < 50:
            recommendations.append("Share the poll on social media to increase participation")
        
        if len(vote_counts) > 2:
            low_vote_options = [opt for opt, count in vote_counts.items() if count < total_votes * 0.1]
            if low_vote_options:
                recommendations.append(f"Consider promoting these options: {', '.join(low_vote_options)}")
        
        return {
            "analysis": f"Poll analysis based on {total_votes} votes",
            "winner": {
                "option": winner[0],
                "votes": winner[1],
                "percentage": percentages.get(winner[0], 0)
            },
            "runner_up": {
                "option": runner_up[0],
                "votes": runner_up[1],
                "percentage": percentages.get(runner_up[0], 0)
            },
            "insights": insights,
            "recommendations": recommendations,
            "vote_distribution": percentages
        }
    
    except Exception as e:
        return {
            "analysis": f"Error analyzing poll: {str(e)}",
            "insights": [],
            "recommendations": []
        }

def generate_summary_report(polls_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate a summary report for multiple polls
    """
    try:
        total_polls = len(polls_data)
        total_votes = sum(poll.get('total_votes', 0) for poll in polls_data)
        
        if total_polls == 0:
            return {
                "summary": "No polls available",
                "statistics": {},
                "trends": []
            }
        
        # Calculate average votes per poll
        avg_votes = total_votes / total_polls if total_polls > 0 else 0
        
        # Find most popular poll
        most_popular = max(polls_data, key=lambda x: x.get('total_votes', 0)) if polls_data else None
        
        # Generate trends
        trends = []
        if avg_votes > 10:
            trends.append("High engagement across polls")
        elif avg_votes < 5:
            trends.append("Low engagement - consider better promotion")
        
        active_polls = [poll for poll in polls_data if poll.get('total_votes', 0) > 0]
        if len(active_polls) < total_polls:
            trends.append(f"{total_polls - len(active_polls)} polls have no votes yet")
        
        return {
            "summary": f"Analysis of {total_polls} polls with {total_votes} total votes",
            "statistics": {
                "total_polls": total_polls,
                "total_votes": total_votes,
                "average_votes_per_poll": round(avg_votes, 2),
                "active_polls": len(active_polls)
            },
            "most_popular_poll": {
                "topic": most_popular.get('topic', 'N/A'),
                "votes": most_popular.get('total_votes', 0)
            } if most_popular else None,
            "trends": trends
        }
    
    except Exception as e:
        return {
            "summary": f"Error generating report: {str(e)}",
            "statistics": {},
            "trends": []
        }

def calculate_poll_statistics(poll_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate detailed statistics for a single poll
    """
    try:
        total_votes = poll_data.get('total_votes', 0)
        vote_counts = poll_data.get('vote_counts', {})
        options = poll_data.get('options', [])
        
        if total_votes == 0:
            return {
                "statistics": "No votes to analyze",
                "participation_rate": 0,
                "option_performance": {}
            }
        
        # Calculate option performance
        option_performance = {}
        for option in options:
            votes = vote_counts.get(option, 0)
            percentage = round((votes / total_votes) * 100, 2) if total_votes > 0 else 0
            option_performance[option] = {
                "votes": votes,
                "percentage": percentage,
                "rank": 0  # Will be calculated below
            }
        
        # Calculate ranks
        sorted_options = sorted(option_performance.items(), key=lambda x: x[1]["votes"], reverse=True)
        for rank, (option, stats) in enumerate(sorted_options, 1):
            option_performance[option]["rank"] = rank
        
        # Calculate diversity (how spread out the votes are)
        vote_values = list(vote_counts.values())
        if len(vote_values) > 1:
            import statistics
            diversity_score = statistics.stdev(vote_values) / statistics.mean(vote_values) if statistics.mean(vote_values) > 0 else 0
        else:
            diversity_score = 0
        
        return {
            "statistics": f"Analysis of {total_votes} votes across {len(options)} options",
            "total_votes": total_votes,
            "option_count": len(options),
            "option_performance": option_performance,
            "diversity_score": round(diversity_score, 2),
            "engagement_level": "High" if total_votes > 50 else "Medium" if total_votes > 10 else "Low"
        }
    
    except Exception as e:
        return {
            "statistics": f"Error calculating statistics: {str(e)}",
            "participation_rate": 0,
            "option_performance": {}
        }

def generate_poll_recommendations(poll_data: Dict[str, Any]) -> List[str]:
    """
    Generate actionable recommendations based on poll performance
    """
    try:
        total_votes = poll_data.get('total_votes', 0)
        vote_counts = poll_data.get('vote_counts', {})
        options = poll_data.get('options', [])
        
        recommendations = []
        
        # Low participation recommendations
        if total_votes < 10:
            recommendations.append("🔄 Share the poll on social media to increase participation")
            recommendations.append("📧 Send poll reminders to your network")
        
        # High participation recommendations
        elif total_votes > 100:
            recommendations.append("🎉 Great participation! Consider creating follow-up polls")
            recommendations.append("📊 Share the results with participants")
        
        # Option performance recommendations
        if len(vote_counts) > 2:
            max_votes = max(vote_counts.values()) if vote_counts else 0
            min_votes = min(vote_counts.values()) if vote_counts else 0
            
            if max_votes > min_votes * 3:  # High disparity
                recommendations.append("⚖️ Consider why some options are much more popular")
                recommendations.append("💡 Review less popular options - are they clearly worded?")
        
        # Engagement recommendations
        if total_votes > 0:
            winning_option = max(vote_counts, key=vote_counts.get)
            winning_percentage = round((vote_counts[winning_option] / total_votes) * 100, 2)
            
            if winning_percentage < 35:  # Close race
                recommendations.append("🏁 Results are close! Consider extending the poll duration")
            elif winning_percentage > 70:  # Clear winner
                recommendations.append("🏆 Clear winner! Consider implementing the winning option")
        
        # Default recommendations if none generated
        if not recommendations:
            recommendations.append("📈 Monitor poll performance and engagement")
            recommendations.append("🔍 Analyze voting patterns for insights")
        
        return recommendations[:5]  # Limit to 5 recommendations
    
    except Exception as e:
        return [f"Error generating recommendations: {str(e)}"]