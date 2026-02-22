# Trend Watcher 🚀

A CLI tool that fetches trending GitHub repositories, analyzes them, and generates daily summaries.

## Features

- 📊 Fetches trending repos from GitHub
- 🏷️ Categorizes by language and topic
- 📝 Generates markdown reports
- ⏰ Cron-friendly for daily runs
- 🍺 Built with lobster energy

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Fetch today's trends
trend-watcher fetch

# Generate report for specific date
trend-watcher report 2026-02-22

# List cached trends
trend-watcher list
```

## Configuration

Set your GitHub token:
```bash
export GITHUB_TOKEN=your_token_here
```

## Cron Setup

```bash
# Daily at 9 AM
0 9 * * * cd /path/to/trend-watcher && trend-watcher fetch
```

## License

MIT - See LICENSE
