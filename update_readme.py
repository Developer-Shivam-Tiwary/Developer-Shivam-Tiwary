import json
import os
import re
import urllib.error
import urllib.request

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "Developer-Shivam-Tiwary")
TOKEN = os.environ.get("GITHUB_TOKEN")

README_PATH = "README.md"
CERTIFICATIONS_PATH = "certifications.json"

FALLBACK_PROJECTS = [
    {
        "name": "Employee Payroll Management System",
        "url": "https://github.com/Developer-Shivam-Tiwary/EmployeePayrollSystem",
        "description": "Core Java payroll engine with full CRUD, automated salary calculations (HRA, DA, PF, Tax), and salary slip generation",
        "focus": "Core Java + OOP",
    },
    {
        "name": "Number Guessing Game",
        "url": "https://github.com/Developer-Shivam-Tiwary/java-number-guessing-game",
        "description": "A simple Java CLI-based Number Guessing Game built to practice problem-solving, logical thinking, random number generation, loops, conditional statements, and user input handling.",
        "focus": "Core Java + Basic Logic",
    },
    {
        "name": "Basic Calculator",
        "url": "https://github.com/Developer-Shivam-Tiwary/basic-calculator",
        "description": "Interactive web-based arithmetic calculator with responsive layout",
        "focus": "JavaScript + Frontend",
    },
]


def fetch_featured_repos(username: str) -> list[dict]:
    url = f"https://api.github.com/users/{username}/repos?type=public&sort=updated&per_page=100"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "update-readme-script",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Warning: GitHub API request failed ({exc}); using fallback projects.")
        return []

    featured = []
    for repo in repos:
        if repo.get("fork") or repo.get("archived"):
            continue
        if repo.get("name", "").lower() == username.lower():
            continue
        topics = [t.lower() for t in repo.get("topics", [])]
        if "featured" in topics or "project" in topics:
            featured.append(repo)
    return featured


def build_projects_table(repos: list[dict]) -> str:
    lines = [
        "| Project | What it does | Focus |",
        "| :--- | :--- | :--- |",
    ]
    if repos:
        for repo in repos:
            raw_name = repo.get("name", "Project")
            display_name = raw_name.replace("-", " ").replace("_", " ").title()
            html_url = repo.get("html_url", "")
            desc = (repo.get("description") or "No description provided.").replace("|", "\\|").strip()
            lang = repo.get("language") or "Software"
            extra_topics = [
                t.title()
                for t in repo.get("topics", [])
                if t.lower() not in ("featured", "project")
            ]
            focus = f"{lang} + {extra_topics[0]}" if extra_topics else lang
            lines.append(f"| [**{display_name}**]({html_url}) | {desc} | {focus} |")
    else:
        for proj in FALLBACK_PROJECTS:
            lines.append(
                f"| [**{proj['name']}**]({proj['url']}) | {proj['description']} | {proj['focus']} |"
            )
    return "\n".join(lines)


def build_certifications_table(certs_path: str) -> str:
    with open(certs_path, "r", encoding="utf-8") as f:
        certs = json.load(f)

    lines = [
        "| Certification | Issuing Organization | Verification | Domain |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for cert in certs:
        title = cert.get("title", "").replace("|", "\\|")
        issuer = cert.get("issuer", "").replace("|", "\\|")
        v_url = cert.get("verification_url", "")
        v_label = cert.get("verification_label", "View")
        domain = cert.get("domain", "").replace("|", "\\|")
        verification = f"[{v_label}]({v_url})" if v_url else v_label
        lines.append(f"| **{title}** | {issuer} | {verification} | {domain} |")
    return "\n".join(lines)


def replace_section(content: str, start_marker: str, end_marker: str, new_body: str) -> str:
    pattern = re.compile(
        rf"({re.escape(start_marker)})\s*.*?\s*({re.escape(end_marker)})",
        re.DOTALL,
    )
    if not pattern.search(content):
        raise ValueError(f"Markers {start_marker} / {end_marker} not found in {README_PATH}")
    return pattern.sub(rf"\1\n{new_body}\n\2", content, count=1)


def main() -> None:
    with open(README_PATH, "r", encoding="utf-8") as f:
        original = f.read()

    featured_repos = fetch_featured_repos(USERNAME)
    projects_table = build_projects_table(featured_repos)
    certs_table = build_certifications_table(CERTIFICATIONS_PATH)

    updated = replace_section(original, "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->", projects_table)
    updated = replace_section(updated, "<!-- CERTIFICATIONS:START -->", "<!-- CERTIFICATIONS:END -->", certs_table)

    if updated != original:
        with open(README_PATH, "w", encoding="utf-8") as f:
            f.write(updated)
        print("README.md updated successfully.")
    else:
        print("No changes needed in README.md.")


main()
