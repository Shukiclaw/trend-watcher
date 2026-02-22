"""Tests for trend-watcher."""

import pytest
from datetime import datetime
from trend_watcher import TrendWatcher, Repository


@pytest.fixture
def watcher(tmp_path):
    return TrendWatcher(data_dir=str(tmp_path))


@pytest.fixture
def sample_repo():
    return Repository(
        name="test-repo",
        full_name="user/test-repo",
        description="A test repository",
        url="https://github.com/user/test-repo",
        stars=100,
        stars_today=10,
        language="Python",
        topics=["testing", "example"],
        fetched_at=datetime.now().isoformat()
    )


def test_save_and_load_trends(watcher, sample_repo):
    """Test saving and loading trends."""
    repos = [sample_repo]
    date = "2026-02-22"
    
    # Save
    filepath = watcher.save_trends(repos, date)
    assert filepath.exists()
    
    # Load
    loaded = watcher.load_trends(date)
    assert len(loaded) == 1
    assert loaded[0].name == "test-repo"


def test_generate_report(watcher, sample_repo):
    """Test report generation."""
    date = "2026-02-22"
    watcher.save_trends([sample_repo], date)
    
    report = watcher.generate_report(date)
    assert "GitHub Trend Report" in report
    assert "test-repo" in report
    assert "Python" in report


def test_list_dates(watcher, sample_repo):
    """Test listing available dates."""
    watcher.save_trends([sample_repo], "2026-02-22")
    watcher.save_trends([sample_repo], "2026-02-21")
    
    dates = watcher.list_dates()
    assert len(dates) == 2
    assert "2026-02-22" in dates
    assert "2026-02-21" in dates
