"""Is a repo a real, maintained project? Read-only facts for a human judgement:
python scripts/vet_repo.py owner/repo [...]"""
import json, subprocess, sys
from collections import Counter
from datetime import datetime, timezone

def gh(path, *a):
    p = subprocess.run(["gh", "api", "-X", "GET", path, *a], capture_output=True, text=True, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else None

BOT_NAMES = ("bot", "github-actions", "semantic-release", "renovate", "dependabot", "copilot", "claude", "codex", "devin")
for repo in sys.argv[1:]:
    r = gh(f"repos/{repo}") or {}
    commits = gh(f"repos/{repo}/commits", "-f", "per_page=60") or []
    def who(c):
        a = c.get("author") or {}
        return (a.get("login") or c["commit"]["author"]["name"] or "?", a.get("type", "?"))
    authors = Counter(who(c)[0] for c in commits)
    isbot = lambda n: any(b in n.lower() for b in BOT_NAMES)
    bot_commits = sum(v for n, v in authors.items() if isbot(n))
    msgs = [c["commit"]["message"].splitlines()[0][:60] for c in commits[:6]]
    branches = Counter()
    contribs = gh(f"repos/{repo}/contributors", "-f", "per_page=100", "-f", "anon=1") or []
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(r["created_at"].replace("Z", "+00:00"))).days if r else None
    print(f"## {repo}\n  stars={r.get('stargazers_count')} forks={r.get('forks_count')} age_days={age} mirror={bool(r.get('mirror_url'))} "
          f"fork={r.get('fork')} archived={r.get('archived')} contributors={len(contribs)}\n"
          f"  last60 commits: human-looking authors={len([n for n in authors if not isbot(n)])} "
          f"bot-authored={bot_commits}/{len(commits)}  top={authors.most_common(4)}\n  msgs={msgs}")
