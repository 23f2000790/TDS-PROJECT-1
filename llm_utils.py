# llm_utils.py
import os
import requests
import json

AI_PIPE_URL = os.getenv("AI_PIPE_URL")
AI_PIPE_TOKEN = os.getenv("AI_PIPE_TOKEN")

def call_aipipe_api(system_prompt: str, user_prompt: str) -> list[dict]:
    print("Calling AI Pipe API...")

    if not AI_PIPE_URL or not AI_PIPE_TOKEN:
        raise Exception("AI_PIPE_URL and AI_PIPE_TOKEN must be set in the .env file.")

    headers = {"Authorization": f"Bearer {AI_PIPE_TOKEN}", "Content-Type": "application/json"}
    
    payload = {
        "model": "google/gemini-2.5-flash",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "response_format": {"type": "json_object"}
    }
    
    response = requests.post(AI_PIPE_URL, headers=headers, json=payload)
    
    if response.status_code == 200:
        try:
            response_data = response.json()
            json_string = response_data['choices'][0]['message']['content']
            files = json.loads(json_string)
            print("✅ AI Pipe generated files successfully.")
            return files
        except (json.JSONDecodeError, KeyError) as e:
            print(f"❌ AI Pipe Error: Failed to parse JSON response. Error: {e}")
            print(f"Raw Response Text: {response.text}")
            raise Exception("LLM did not return valid JSON.")
    else:
        print(f"❌ AI Pipe Error: API call failed with status {response.status_code}. Response: {response.text}")
        raise Exception("Failed to get response from LLM API.")

def generate_code_from_brief(brief: str, checks: list[str], attachments: list[dict]) -> list[dict]:
    """Generates code by calling the AI Pipe API, now including README and attachments."""
    system_prompt = """
    You are an expert web developer. Your task is to generate a set of files for a single-page web application based on a brief.
    You MUST also generate a professional README.md file for the project. The README should include these sections:
    - **Project Title**: A clear title.
    - **Summary**: A brief explanation of what the application does.
    - **Setup**: Instructions on how to set up and run the project (mention it's a static site).
    - **Code Explanation**: A short description of the key files (e.g., index.html).
    - **License**: Mention that the project is under the MIT License.
    
    You MUST return the output as a single, valid JSON array of objects.
    Each object must have "name" (e.g., "index.html", "README.md") and "content" keys.
    """
    
    user_prompt = f"""
    Brief: "{brief}"
    Evaluation Checks: {json.dumps(checks)}
    Attachments: {json.dumps(attachments) if attachments else "No attachments provided."}

    Generate the code for the web application and the README.md file.
    """
    return call_aipipe_api(system_prompt, user_prompt)

def update_code_from_brief(brief: str, checks: list[str], existing_files: list[dict], attachments: list[dict]) -> list[dict]:
    """Updates existing code by calling the AI Pipe API, now including attachments."""
    system_prompt = """
    You are an expert web developer who refactors existing code.
    Based on the new brief and checks, modify the provided source code. You must also update the README.md file to reflect any changes.
    You MUST return the complete, updated code for all necessary files as a single, valid JSON array of objects.
    Each object must have "name" and "content" keys.
    """

    user_prompt = f"""
    New Brief: "{brief}"
    New Evaluation Checks: {json.dumps(checks)}
    Existing Files: {json.dumps(existing_files)}
    New Attachments: {json.dumps(attachments) if attachments else "No new attachments provided."}

    Update the code and the README.md to meet the new requirements.
    """
    return call_aipipe_api(system_prompt, user_prompt)