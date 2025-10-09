from pyscript import Element, html

class PollDisplay:
    def __init__(self):
        self.polls = []

    def fetch_polls(self):
        # Fetch polls from the backend API
        fetch("http://localhost:8000/api/polls")
            .then(response => response.json())
            .then(data => {
                self.polls = data;
                self.render_polls();
            });

    def render_polls(self):
        poll_container = Element("poll-container");
        poll_container.clear();

        for poll in self.polls:
            poll_element = html.div(
                html.h3(poll['topic']),
                html.ul(
                    *[html.li(option) for option in poll['options']]
                ),
                html.p(f"Votes: {poll['votes']}")
            )
            poll_container.append(poll_element);

    def start(self):
        self.fetch_polls();

poll_display = PollDisplay();
poll_display.start();