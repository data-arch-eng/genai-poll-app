# File: /genai-poll-app/genai-poll-app/frontend/js/poll_manager.py

from js import fetch, document, console

class PollManager:
    def __init__(self):
        self.polls = []

    async def create_poll(self, topic, options):
        response = await fetch('/api/polls', {
            'method': 'POST',
            'headers': {
                'Content-Type': 'application/json'
            },
            'body': JSON.stringify({'topic': topic, 'options': options})
        })
        if response.ok:
            data = await response.json()
            self.polls.append(data)
            self.display_polls()
        else:
            console.error('Failed to create poll')

    async def vote(self, poll_id, option_index):
        response = await fetch(f'/api/polls/{poll_id}/vote', {
            'method': 'POST',
            'headers': {
                'Content-Type': 'application/json'
            },
            'body': JSON.stringify({'option_index': option_index})
        })
        if response.ok:
            console.log('Vote recorded')
            self.display_polls()
        else:
            console.error('Failed to vote')

    async def fetch_polls(self):
        response = await fetch('/api/polls')
        if response.ok:
            self.polls = await response.json()
            self.display_polls()
        else:
            console.error('Failed to fetch polls')

    def display_polls(self):
        poll_container = document.getElementById('poll-container')
        poll_container.innerHTML = ''
        for poll in self.polls:
            poll_element = document.createElement('div')
            poll_element.innerHTML = f"<h3>{poll['topic']}</h3>"
            for index, option in enumerate(poll['options']):
                option_element = document.createElement('button')
                option_element.innerHTML = option
                option_element.bind('click', lambda e, poll_id=poll['id'], index=index: self.vote(poll_id, index))
                poll_element.appendChild(option_element)
            poll_container.appendChild(poll_element)

poll_manager = PollManager()
poll_manager.fetch_polls()