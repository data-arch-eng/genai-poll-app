from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message')
    response = get_chatbot_response(user_input)
    return jsonify({'response': response})

def get_chatbot_response(message):
    # Replace with the actual endpoint of the Ollama LLM
    ollama_endpoint = "http://ollama-api/chat"
    payload = {'message': message}
    response = requests.post(ollama_endpoint, json=payload)
    if response.status_code == 200:
        return response.json().get('response')
    return "Sorry, I couldn't process your request."

if __name__ == '__main__':
    app.run(debug=True)