import os
import time
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Request, HTTPException
import requests
import github_utils
import llm_utils

STUDENT_SECRET = os.getenv("STUDENT_SECRET")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_OWNER = os.getenv("GITHUB_OWNER")

app = FastAPI()


def validate_secret(secret: str):
    """Validates the incoming secret."""
    if secret != STUDENT_SECRET:
        raise HTTPException(status_code=403, detail="Invalid secret.")


def notify_evaluation_server(url: str, payload: dict):
    """Sends the final results to the evaluation server with retries."""
    print(f"📢 Notifying evaluation server at {url}...")

    print(f"📦 Sending payload: {json.dumps(payload, indent=2)}")

    max_retries = 4
    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            print("✅ Evaluation server notified successfully.")
            return
        except requests.exceptions.RequestException as e:
            print(f"❌ Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                delay = 2 ** attempt
                print(f"Retrying in {delay} second(s)...")
                time.sleep(delay)
            else:
                print("❌ All retry attempts failed. Could not notify evaluation server.")


@app.post("/handle-task")
async def handle_task(request: Request):
    start_time = datetime.now()
    data = await request.json()
    validate_secret(data.get("secret"))

    brief = data.get("brief")
    checks = data.get("checks")
    round_num = data.get("round")
    task_id = data.get("task")
    evaluation_url = data.get("evaluation_url")
    attachments = data.get("attachments", [])
    repo_name = f"llm-gen-{task_id}"

    try:
        response_payload = {}
        if round_num == 1:
            print(f"--- Starting Round 1 for task: {task_id} ---")
            files = llm_utils.generate_code_from_brief(brief, checks, attachments)
            repo_url = github_utils.create_github_repo(repo_name, GITHUB_TOKEN)
            commit_sha = github_utils.push_files_to_repo(GITHUB_OWNER, repo_name, files, GITHUB_TOKEN,
                                                          "Initial commit")
            pages_url = github_utils.enable_github_pages(GITHUB_OWNER, repo_name, GITHUB_TOKEN)

            response_payload = {
                "repo_url": repo_url, "commit_sha": commit_sha, "pages_url": pages_url,
            }

        elif round_num == 2:
            print(f"--- Starting Round 2 for task: {task_id} ---")

            content, _ = github_utils.get_file_content_and_sha(GITHUB_OWNER, repo_name, "index.html", GITHUB_TOKEN)
            readme_content, _ = github_utils.get_file_content_and_sha(GITHUB_OWNER, repo_name, "README.md",
                                                                      GITHUB_TOKEN)

            if content is None:
                raise Exception("Could not find index.html to update for Round 2.")

            existing_files = [{"name": "index.html", "content": content}]
            if readme_content:
                existing_files.append({"name": "README.md", "content": readme_content})

            updated_files = llm_utils.update_code_from_brief(brief, checks, existing_files, attachments)

            commit_sha = github_utils.push_files_to_repo(GITHUB_OWNER, repo_name, updated_files, GITHUB_TOKEN,
                                                          "Update for Round 2")

            response_payload = {
                "repo_url": f"https://github.com/{GITHUB_OWNER}/{repo_name}",
                "commit_sha": commit_sha,
                "pages_url": f"https://{GITHUB_OWNER}.github.io/{repo_name}/"
            }

        response_payload.update({
            "email": data.get("email"), "task": task_id, "round": round_num, "nonce": data.get("nonce"),
        })

        notify_evaluation_server(evaluation_url, response_payload)

        end_time = datetime.now()
        total_time = end_time - start_time
        print(f"--- ⏱️ Total execution time: {total_time} ---")

        return {"status": "success", "message": f"Round {round_num} completed and evaluation server notified."}

    except Exception as e:
        print(f"❌ An error occurred: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def read_root():
    return {"message": "LLM Code Deployment server is running!"}