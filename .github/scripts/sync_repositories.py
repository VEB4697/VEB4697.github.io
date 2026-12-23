import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


OWNER = "VEB4697"
OUTPUT = Path("repositories.json")
API_URL = f"https://api.github.com/users/{OWNER}/repos"
FEATURED_REPOSITORIES = {
    "underwater-rov",
    "ai-agrobot",
    "hexapod-mineral-tester",
    "home-automation-bot",
    "rc-glider-drop-drone",
}


def fetch_page(page):
    request = Request(
        f"{API_URL}?type=owner&sort=updated&direction=desc&per_page=100&page={page}",
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "VEB4697-portfolio-repository-sync",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")

    try:
        with urlopen(request, timeout=30) as response:
            data = json.load(response)
    except (HTTPError, URLError, TimeoutError) as error:
        raise RuntimeError(f"GitHub API request failed: {error}") from error

    if not isinstance(data, list):
        raise RuntimeError("GitHub API returned an unexpected repository list.")
    return data


def main():
    repositories = []
    page = 1
    while True:
        batch = fetch_page(page)
        for repository in batch:
            if (
                repository.get("private")
                or repository.get("fork")
                or repository.get("archived")
                or repository.get("name", "").lower() == "veb4697.github.io"
                or repository.get("name", "").lower() in FEATURED_REPOSITORIES
            ):
                continue
            repositories.append(
                {
                    "name": repository["name"],
                    "description": repository.get("description") or "",
                    "html_url": repository["html_url"],
                    "language": repository.get("language"),
                    "stargazers_count": repository.get("stargazers_count", 0),
                    "updated_at": repository["updated_at"],
                }
            )
        if len(batch) < 100:
            break
        page += 1

    repositories.sort(key=lambda repository: repository["updated_at"], reverse=True)
    OUTPUT.write_text(
        json.dumps(repositories, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(repositories)} public project repositories to {OUTPUT}.")


if __name__ == "__main__":
    main()
