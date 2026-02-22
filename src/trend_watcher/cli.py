"""
Trend Watcher CLI
"""

import click
from datetime import datetime
from . import TrendWatcher


@click.group()
@click.option('--data-dir', help='Directory to store trend data')
@click.pass_context
def cli(ctx, data_dir):
    """GitHub Trend Watcher - Track trending repositories."""
    ctx.ensure_object(dict)
    ctx.obj['watcher'] = TrendWatcher(data_dir)


@cli.command()
@click.option('--since', default='daily', help='Time period (daily/weekly/monthly)')
@click.pass_context
def fetch(ctx, since):
    """Fetch today's trending repositories."""
    watcher = ctx.obj['watcher']
    
    click.echo(f"🚀 Fetching {since} trends...")
    
    try:
        repos = watcher.fetch_trending(since)
        filepath = watcher.save_trends(repos)
        click.echo(f"✅ Saved {len(repos)} repositories to {filepath}")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.argument('date', required=False)
@click.option('--output', '-o', help='Output file (default: print to stdout)')
@click.pass_context
def report(ctx, date, output):
    """Generate a markdown report for a specific date (YYYY-MM-DD)."""
    watcher = ctx.obj['watcher']
    
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    click.echo(f"📊 Generating report for {date}...")
    
    report_md = watcher.generate_report(date)
    
    if output:
        with open(output, 'w') as f:
            f.write(report_md)
        click.echo(f"✅ Report saved to {output}")
    else:
        click.echo(report_md)


@cli.command()
@click.pass_context
def list(ctx):
    """List all available trend dates."""
    watcher = ctx.obj['watcher']
    dates = watcher.list_dates()
    
    if not dates:
        click.echo("No trend data available yet.")
    else:
        click.echo("Available trend dates:")
        for date in dates:
            click.echo(f"  - {date}")


if __name__ == '__main__':
    cli()
