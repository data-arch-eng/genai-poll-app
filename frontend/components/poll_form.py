from pyscript import Element, html

def create_poll():
    topic = Element('poll-topic').element.value
    options = Element('poll-options').element.value.split(',')
    # Call the backend API to create a poll
    # Example: fetch('/api/polls', { method: 'POST', body: JSON.stringify({ topic, options }) })
    print(f"Poll created with topic: {topic} and options: {options}")

def render_poll_form():
    return html("""
        <div>
            <h2>Create a New Poll</h2>
            <input type="text" id="poll-topic" placeholder="Poll Topic" />
            <input type="text" id="poll-options" placeholder="Options (comma separated)" />
            <button id="create-poll-button">Create Poll</button>
        </div>
    """)

Element('create-poll-button').element.onclick = create_poll
Element('poll-form-container').element.innerHTML = render_poll_form()