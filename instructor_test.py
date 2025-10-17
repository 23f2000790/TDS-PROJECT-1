import requests
import json
import os
from dotenv import load_dotenv
import random
import string

load_dotenv()

STUDENT_API_ENDPOINT = "https://vivek151205-llm-code-deploy-project-1-tds.hf.space/handle-task"
STUDENT_SECRET = os.getenv("STUDENT_SECRET")

random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
TASK_ID = f"live-task-manager-{random_suffix}"
print(f"ℹ️  Using unique TASK_ID: {TASK_ID}")



round1_payload = {
  "email": "student@example.com",
  "secret": STUDENT_SECRET,
  "task": TASK_ID,
  "round": 1,
  "nonce": "live-test-nonce",
  "brief": """
  Build a fully interactive, single-page "Task Manager" application.
  The app should have a title, an input field and a button to add tasks, and a list to display them.
  Users must be able to add new tasks and click on a task to mark it as complete.
  The visual design should be clean and modern, with a centered layout and polished styles for the form and task list.
  Completed tasks should have a line-through.
  """,
  "checks": [],
  "evaluation_url": "https://eo5zjpaq9mhcg89.m.pipedream.net",
  "attachments": []
}


def send_test_request(payload):
    """Sends a test POST request to your live server."""
    try:
        print(f"🚀 Sending test request to LIVE URL: {STUDENT_API_ENDPOINT}...")
        response = requests.post(STUDENT_API_ENDPOINT, json=payload, timeout=300) # 5 minute timeout
        
        print("\n--- Server Response ---")
        print(f"Status Code: {response.status_code}")
        
        if 200 <= response.status_code < 300:
            print("✅ Request successful!")
            print("Response JSON:")
            print(json.dumps(response.json(), indent=2))
        else:
            print("❌ Request failed!")
            print("Error details:")
            print(response.text)
            
    except requests.exceptions.RequestException as e:
        print(f"\n❌ An error occurred: {e}")

if __name__ == "__main__":
    send_test_request(round1_payload)