"""
Trend Watcher - GitHub Trending Repository Tracker
"""

import os
import json
import requests
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class Repository:
    name: str
    full_name: str
    description: str
    url: str
    stars: int
    stars_today: int
    language: str
    topics: List[str]
    fetched_at: str


class TrendWatcher:
    def __init__(self, data_dir: str = None):
        self.data_dir = Path(data_dir) if data_dir else Path.home() / ".trend-watcher"
        self.data_dir.mkdir(exist_ok=True)
        self.github_token = os.getenv("GITHUB_TOKEN")
        
    def fetch_trending(self, since: str = "daily") -> List[Repository]:
        """Fetch trending repositories from GitHub."""
        url = "https://api.github.com/search/repositories"
        
        # Calculate date range based on 'since'
        if since == "daily":
            date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        elif since == "weekly":
            date = (datetime.now() - timedelta(weeks=1)).strftime("%Y-%m-%d")
        else:
            date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        
        params = {
            "q": f"created:>{date}",
            "sort": "stars",
            "order": "desc",
            "per_page": 30
        }
        
        headers = {}
        if self.github_token:
            headers["Authorization"] = f"token {self.github_token}"
        
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        repos = []
        
        for item in data.get("items", []):
            repo = Repository(
                name=item["name"],
                full_name=item["full_name"],
                description=item.get("description", "") or "",
                url=item["html_url"],
                stars=item["stargazers_count"],
                stars_today=item.get("stargazers_count", 0),  # Approximation
                language=item.get("language") or "Unknown",
                topics=item.get("topics", []),
                fetched_at=datetime.now().isoformat()
            )
            repos.append(repo)
        
        return repos
    
    def save_trends(self, repos: List[Repository], date: str = None):
        """Save trends to disk."""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        filepath = self.data_dir / f"trends_{date}.json"
        data = [asdict(r) for r in repos]
        
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)
        
        return filepath
    
    def load_trends(self, date: str) -> List[Repository]:
        """Load trends from disk."""
        filepath = self.data_dir / f"trends_{date}.json"
        
        if not filepath.exists():
            return []
        
        with open(filepath) as f:
            data = json.load(f)
        
        return [Repository(**r) for r in data]
    
    def generate_report(self, date: str = None) -> str:
        """Generate a markdown report."""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        repos = self.load_trends(date)
        
        if not repos:
            return f"# Trend Report - {date}\n\nNo data available. Run `trend-watcher fetch` first."
        
        # Group by language
        by_language = {}
        for repo in repos:
            lang = repo.language or "Unknown"
            if lang not in by_language:
                by_language[lang] = []
            by_language[lang].append(repo)
        
        # Generate report
        lines = [
            f"# GitHub Trend Report - {date}",
            "",
            f"Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            f"## Summary\n\nTotal repositories: {len(repos)}",
            ""
        ]
        
        # Top repositories
        lines.extend([
            "## 🔥 Top Repositories",
            ""
        ])
        
        for i, repo in enumerate(repos[:10], 1):
            lines.extend([
                f"{i}. **{repo.full_name}** ({repo.stars} ⭐)",
                f"   - {repo.description[:100]}{'...' if len(repo.description) > 100 else ''}",
                f"   - [View on GitHub]({repo.url})",
                ""
            ])
        
        # By language
        lines.extend([
            "## 📊 By Language",
            ""
        ])
        
        for lang, lang_repos in sorted(by_language.items(), key=lambda x: -len(x[1])):
            lines.append(f"- **{lang}**: {len(lang_repos)} repos")
        
        lines.append("")
        
        return "\n".join(lines)
    
    def list_dates(self) -> List[str]:
        """List all available trend dates."""
        dates = []
        for f in self.data_dir.glob("trends_*.json"):
            date = f.stem.replace("trends_", "")
            dates.append(date)
        return sorted(dates, reverse=True)
