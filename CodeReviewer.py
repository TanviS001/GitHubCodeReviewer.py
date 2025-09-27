import os
import requests
from groq import Groq

GROQ_API_KEY = os.getenv("")
GITHUB_TOKEN = os.getenv("")
GITHUB_API = "https://api.github.com"

def get_pr_diff(owner: str, repo: str, pr_number: int) -> str:
    """
    Fetch the Pull Request (PR) diff from GitHub.
    A "diff" shows what code was added/removed in the PR.
    """
    url = f"{GITHUB_API}/repos/{owner}/{repo}/pulls/{pr_number}"
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3.diff"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.text

def review_code(client, diff: str, max_comments: int = 4) -> str:
    """
    Sends the PR diff to the Groq LLM for review feedback.
    """
    prompt = f"""
    You are a senior software engineer doing a code review.
    Review the following Pull Request diff:

    {diff}

    Please provide at most {max_comments} structured comments with:
    1. Potential issues (bugs, performance, readability, style).
    2. Suggestions for improvement.
    3. Security or best practice concerns if any.
    Keep feedback concise and actionable.
    """
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_completion_tokens=600,
    )
    return response.choices[0].message.content.strip()

if __name__ == "__main__":
    owner = "QaisQadeer"
    repo = "calculator-demo"
    pr_number = 1

    client = Groq(api_key=GROQ_API_KEY)

    diff = get_pr_diff(owner, repo, pr_number)

    review = review_code(client, diff, max_comments=4)

    print("\n--- Pull Request Diff ---\n")
    print(diff)
    print("\n--- AI Code Review ---\n")
    print(review)
