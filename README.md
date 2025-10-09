# GenAI Poll App

## Overview
The GenAI Poll App is a web application that allows users to create, conduct, and analyze polls using advanced AI technologies. It integrates a chatbot for user interaction and insights generation, leveraging FastAPI for the backend and a modern frontend built with PyScript.

## Features
- **Poll Creation**: Users can create polls with various options.
- **Poll Participation**: Users can vote on existing polls.
- **Poll Analysis**: The app provides insights and analytics on poll results.
- **Chatbot Integration**: A chatbot is available for user queries and analysis of poll data.

## Technologies Used
- **Backend**: FastAPI, SQLite, LangChain, Ollama LLM
- **Frontend**: PyScript, HTML, CSS, JavaScript
- **Database**: SQLite for storing poll and voting data

## Project Structure
```
genai-poll-app
├── backend
│   ├── app
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── api
│   │   │   ├── __init__.py
│   │   │   ├── polls.py
│   │   │   ├── chat.py
│   │   │   └── analysis.py
│   │   ├── models
│   │   │   ├── __init__.py
│   │   │   ├── poll.py
│   │   │   └── response.py
│   │   ├── services
│   │   │   ├── __init__.py
│   │   │   ├── poll_generator.py
│   │   │   ├── chat_service.py
│   │   │   └── analysis_service.py
│   │   ├── database
│   │   │   ├── __init__.py
│   │   │   ├── connection.py
│   │   │   └── migrations
│   │   │       └── __init__.py
│   │   └── config
│   │       ├── __init__.py
│   │       └── settings.py
│   ├── requirements.txt
│   └── database.db
├── frontend
│   ├── index.html
│   ├── css
│   │   └── style.css
│   ├── js
│   │   ├── main.py
│   │   ├── poll_manager.py
│   │   └── chat_interface.py
│   └── components
│       ├── poll_form.py
│       ├── poll_display.py
│       └── chat_widget.py
├── langchain
│   ├── __init__.py
│   ├── chains
│   │   ├── __init__.py
│   │   ├── poll_generation.py
│   │   └── analysis_chain.py
│   └── graphs
│       ├── __init__.py
│       └── poll_workflow.py
├── ollama
│   ├── __init__.py
│   ├── models
│   │   └── __init__.py
│   └── config.py
├── requirements.txt
├── docker-compose.yml
└── README.md
```

## Setup Instructions
1. Clone the repository:
   ```
   git clone <repository-url>
   cd genai-poll-app
   ```

2. Install the required dependencies:
   ```
   pip install -r backend/requirements.txt
   ```

3. Run the backend server:
   ```
   cd backend 
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. Run the frontend 
   ```
   cd frontend
   python -m http.server 8080
   Open `http://localhost:8080/enhanced_index.html` in a web browser to access the application.

## Usage
- Create a new poll using the poll creation form.
- Participate in existing polls by selecting options and submitting your vote.
- Use the chatbot to ask questions about poll results and receive insights.

Contributions are welcome! Please submit a pull request or open an issue for any enhancements or bug fixes.

## License
This project is licensed under the MIT License.