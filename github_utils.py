import requests
import base64
import json

BASE_URL = "https://api.github.com"

def get_headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github.v3+json"
    }

def create_github_repo(repo_name: str, token: str) -> str:
    """Creates a public GitHub repository."""
    url = f"{BASE_URL}/user/repos"
    payload = {
        "name": repo_name,
        "private": False,
        "auto_init": True, 
        "license_template": "mit"
    }
    response = requests.post(url, headers=get_headers(token), data=json.dumps(payload))
    if response.status_code == 201:
        print(f"✅ Repository '{repo_name}' created successfully.")
        return response.json()["html_url"]
    else:
        print(f"❌ Failed to create repository. Status: {response.status_code}, Info: {response.text}")
        raise Exception("Failed to create GitHub repo.")

def get_file_content_and_sha(owner: str, repo_name: str, path: str, token: str) -> tuple[str | None, str | None]:
    """Fetches the content and SHA of a file. Returns (None, None) if not found."""
    url = f"{BASE_URL}/repos/{owner}/{repo_name}/contents/{path}"
    response = requests.get(url, headers=get_headers(token))
    if response.status_code == 200:
        data = response.json()
        content = base64.b64decode(data['content']).decode('utf-8')
        sha = data['sha']
        return content, sha
    return None, None

def push_files_to_repo(owner: str, repo_name: str, files: list[dict], token: str, commit_message: str) -> str:
    """Pushes files, creating or updating them as needed."""
    latest_commit_sha = None
    for file in files:
        file_path = file["name"]
        content = file["content"]
        
        _, current_sha = get_file_content_and_sha(owner, repo_name, file_path, token)
        
        url = f"{BASE_URL}/repos/{owner}/{repo_name}/contents/{file_path}"
        encoded_content = base64.b64encode(content.encode('utf-8')).decode('utf-8')
        
        payload = {"message": commit_message, "content": encoded_content}
        
        if current_sha:
            payload["sha"] = current_sha
            print(f"Updating file '{file_path}'...")
        else:
            print(f"Creating new file '{file_path}'...")

        response = requests.put(url, headers=get_headers(token), data=json.dumps(payload))
        
        if response.status_code in [200, 201]:
            print(f"✅ File '{file_path}' pushed successfully.")
            latest_commit_sha = response.json()["commit"]["sha"]
        else:
            print(f"❌ Failed to push file '{file_path}'. Status: {response.status_code}, Info: {response.text}")
            raise Exception(f"Failed to push file '{file_path}'.")

    if not latest_commit_sha:
        raise Exception("Could not get commit SHA.")
    
    return latest_commit_sha

def enable_github_pages(owner: str, repo_name: str, token: str) -> str:
    """Enables GitHub Pages for the repository."""
    url = f"{BASE_URL}/repos/{owner}/{repo_name}/pages"
    payload = {
        "source": {
            "branch": "main",
            "path": "/"
        }
    }
    response = requests.post(url, headers=get_headers(token), data=json.dumps(payload))
    
    if response.status_code == 201:
        pages_url = response.json()["html_url"]
        print(f"✅ GitHub Pages enabled. URL will be: {pages_url}")
        return pages_url
    else:
        print(f"❌ Failed to enable GitHub Pages. Status: {response.status_code}, Info: {response.text}")
        get_response = requests.get(url, headers=get_headers(token))
        if get_response.status_code == 200:
            pages_url = get_response.json()["html_url"]
            print("ℹ️ GitHub Pages was already enabled.")
            return pages_url
        raise Exception("Failed to enable GitHub Pages.")