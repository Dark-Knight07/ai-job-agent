from http.server import BaseHTTPRequestHandler
import json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        response = {
            "status": "🤖 AI Job Agent is Running!",
            "owner": "Junaidi Owais",
            "title": "M365 & Cloud Infrastructure Engineer",
            "features": [
                "Searches jobs from Naukri, LinkedIn, Glassdoor, Indeed",
                "Finds real HR emails",
                "Writes personalized emails with Groq AI",
                "Sends resume via Gmail",
                "Auto follow-up after 3 days",
                "Telegram controlled",
                "Excel tracker with 3 sheets"
            ],
            "telegram": "Send /apply to start the agent",
            "github": "https://github.com/Dark-Knight07/ai-job-agent"
        }
        self.wfile.write(json.dumps(response, indent=2).encode())
