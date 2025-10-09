# chat_interface.py

from fastapi import HTTPException
import requests

class ChatInterface:
    def __init__(self, api_url):
        self.api_url = api_url

    def send_message(self, message):
        response = requests.post(f"{self.api_url}/chat", json={"message": message})
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="Error communicating with chatbot")
        return response.json()

    def display_response(self, response):
        # Logic to display the chatbot response in the frontend
        print("Chatbot response:", response)