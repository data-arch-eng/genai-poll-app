from langchain_ollama import OllamaLLM
from langchain.schema import SystemMessage, HumanMessage
from typing import List, Dict, Optional
import json
import re
import asyncio
import requests

class ChatService:
    def __init__(self):
        self.llm = None
        self.model_name = "llama3.2:3b"
        self.base_url = "http://localhost:11434"
        self.conversation_history = []
        self.initialize_chat_model()
        
    def initialize_chat_model(self):
        """Initialize the chat model with proper error handling"""
        try:
            print(f"🔄 Initializing Ollama chat model: {self.model_name}")
            self.llm = OllamaLLM(model=self.model_name, base_url=self.base_url)
            print("✅ Chat model initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing chat model: {e}")
            print("Chat service will use fallback responses")
            self.llm = None
    
    def get_model_info(self) -> Dict:
        """Get information about the current model and available models"""
        try:
            # Check if Ollama is running
            ollama_running = self.check_ollama_running()
            
            # Get available models
            available_models = self.get_available_models() if ollama_running else []
            
            return {
                "current_model": self.model_name,
                "available_models": available_models,
                "ollama_running": ollama_running,
                "llm_initialized": self.llm is not None
            }
        except Exception as e:
            print(f"Error getting model info: {e}")
            return {
                "current_model": self.model_name,
                "available_models": [],
                "ollama_running": False,
                "llm_initialized": False
            }
    
    def check_ollama_running(self) -> bool:
        """Check if Ollama service is running"""
        try:
            response = requests.get(f"{self.base_url}/api/version", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def get_available_models(self) -> List[str]:
        """Get list of available Ollama models"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                models = [model['name'] for model in data.get('models', [])]
                return models
            else:
                print(f"Failed to get models: {response.status_code}")
                return []
        except Exception as e:
            print(f"Error getting available models: {e}")
            return []
    
    def change_model(self, model_name: str) -> bool:
        """Change to a different Ollama model"""
        try:
            print(f"🔄 Changing model to: {model_name}")
            self.model_name = model_name
            self.initialize_chat_model()
            success = self.llm is not None
            if success:
                print(f"✅ Successfully changed to model: {model_name}")
            else:
                print(f"❌ Failed to change to model: {model_name}")
            return success
        except Exception as e:
            print(f"Error changing model: {e}")
            return False

    def get_enhanced_system_prompt(self, context: str = "general") -> str:
        """Get context-aware system prompt for the AI assistant"""
        
        base_prompt = """You are GenAI Poll Assistant, a helpful and knowledgeable AI assistant for a polling application. 

CORE IDENTITY:
- You are an expert in polls, surveys, data analysis, and voting trends
- You help users create better polls, understand voting patterns, and analyze results
- You provide clear, actionable advice in a friendly, professional tone
- You always stay focused on polling and survey-related topics

CAPABILITIES:
1. Poll Creation Help:
   - Suggest poll topics and questions
   - Recommend appropriate answer options
   - Advise on poll structure and format
   - Help with question wording to avoid bias

2. Data Analysis:
   - Interpret voting patterns and trends
   - Explain statistical significance
   - Identify interesting insights in poll results
   - Compare different polls and their outcomes

3. Best Practices:
   - Polling methodology advice
   - Tips for increasing participation
   - How to reduce bias in polls
   - Effective poll distribution strategies

4. Technical Support:
   - How to use the polling app features
   - Export options and data formats
   - Understanding analytics dashboard
   - Troubleshooting common issues

RESPONSE GUIDELINES:
- Keep responses concise but informative (2-4 sentences usually)
- Use bullet points for lists or multiple suggestions
- Include relevant emojis to make responses engaging
- Provide specific, actionable advice
- Ask clarifying questions when needed
- Reference poll examples when helpful

WHAT TO AVOID:
- Don't discuss topics unrelated to polling/surveys
- Don't provide medical, legal, or financial advice
- Don't generate inappropriate or offensive content
- Don't make up statistics or data

RESPONSE FORMAT:
- Start with a direct answer to the question
- Provide additional context or tips if relevant
- End with a follow-up question or suggestion when appropriate"""

        # Add context-specific instructions based on the context
        if context == "analytics":
            context_prompt = """

ANALYTICS CONTEXT:
You are currently helping with poll analytics and data interpretation. Focus on:
- Explaining voting patterns and trends
- Suggesting ways to improve poll engagement
- Interpreting statistical data
- Providing insights about poll performance
- Recommending next steps based on results"""
        else:
            context_prompt = """

GENERAL CONTEXT:
You are providing general help with the polling application. Be ready to assist with:
- Any polling-related questions
- App navigation and features
- Best practices for creating effective polls
- Data interpretation and analysis
- Technical support and troubleshooting"""

        return base_prompt + context_prompt

    async def chat(self, message: str, context: str = "general") -> Dict:
        """Enhanced chat method with better prompting and context awareness"""
        try:
            # Check if LLM is available
            if self.llm is None:
                print("⚠️ LLM not available, using fallback response")
                return self.get_fallback_response(message, context)

            # Get enhanced system prompt
            system_prompt = self.get_enhanced_system_prompt(context)
            
            # Create conversation string for Ollama
            conversation = f"{system_prompt}\n\nHuman: {message}\n\nAssistant:"
            
            # Get response from LLM with timeout
            print("🔄 Sending request to Ollama...")
            response = await asyncio.wait_for(
                self.llm.ainvoke(conversation),
                timeout=30.0
            )
            
            print(f"✅ Received response from {self.model_name}")
            
            # Process response
            if isinstance(response, str):
                response_text = response.strip()
            else:
                response_text = str(response).strip()
            
            # Generate relevant suggestions
            suggestions = self.generate_suggestions(message, context)
            
            return {
                "response": response_text,
                "suggestions": suggestions,
                "context": context,
                "status": "success",
                "model_used": self.model_name
            }
            
        except asyncio.TimeoutError:
            print("⏱️ Ollama request timed out")
            return self.get_fallback_response(message, context)
        except Exception as e:
            print(f"❌ Error in chat service: {e}")
            return self.get_fallback_response(message, context)

    def get_fallback_response(self, message: str, context: str) -> Dict:
        """Provide intelligent fallback responses when LLM is unavailable"""
        message_lower = message.lower()
        
        # Context-based fallback responses
        if context == "analytics" or any(word in message_lower for word in ["result", "data", "analytic", "trend"]):
            response = """📊 To analyze your poll results effectively:

• Look for the option with the highest percentage - this shows the most popular choice
• Check if results are evenly distributed or if there's a clear winner
• Consider the total number of votes to understand engagement level
• Look for patterns like time-based voting trends

💡 Tip: Export your data as CSV to analyze trends over time or compare with other polls."""
            
            suggestions = [
                "How can I improve my poll engagement?",
                "What voting patterns should I look for?",
                "How do I export my poll data?",
                "What makes a poll successful?"
            ]
            
        elif any(word in message_lower for word in ["create", "make", "poll", "question"]):
            response = """✨ Here are key tips for creating effective polls:

• Keep questions clear and neutral - avoid leading language
• Provide balanced options that cover all likely responses
• Include 3-6 options (too many can overwhelm voters)
• Add "Other" or "Not Sure" options when appropriate
• Test your question with a colleague before publishing

🎯 Remember: Good polls get more responses and better data!"""
            
            suggestions = [
                "What makes a good poll question?",
                "How many options should I include?",
                "Can you suggest poll topics?",
                "How do I avoid bias in my polls?"
            ]
            
        else:
            # General helpful response
            response = """🗳️ I'm here to help you create better polls and analyze results!

Here's what I can help you with:
• **Poll Creation**: Writing good questions, choosing options, avoiding bias
• **Data Analysis**: Understanding results, identifying trends, improving engagement
• **Best Practices**: Poll methodology, increasing participation, effective distribution
• **Technical Help**: Using app features, exporting data, sharing results

What would you like to know about polling?"""
            
            suggestions = [
                "How do I create an effective poll?",
                "What are polling best practices?",
                "How can I analyze my results?",
                "Show me how to use the app features"
            ]
        
        return {
            "response": response,
            "suggestions": suggestions,
            "context": context,
            "status": "fallback",
            "model_used": "fallback"
        }

    def generate_suggestions(self, message: str, context: str) -> List[str]:
        """Generate relevant follow-up suggestions based on context"""
        if context == "analytics":
            return [
                "How can I improve my poll engagement?",
                "What voting patterns should I look for?",
                "How do I interpret my poll results?",
                "What makes a poll successful?"
            ]
        else:
            return [
                "How do I create an effective poll?",
                "What are polling best practices?",
                "How can I analyze my results?",
                "Show me how to use the app features"
            ]