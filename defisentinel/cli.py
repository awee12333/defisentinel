import click
import asyncio
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from .pipeline import RiskPipeline
from .agents.data_collector import DataCollectorAgent
from .db import get_db

console = Console()

@click.group()
def cli():
    """DeFiSentinel — Real-time multi-factor DeFi risk intelligence."""
    pass

@cli.command()
@click.argument("protocol")
def scan(protocol: str):
    """Run risk analysis on a DeFi protocol."""
    console.print(Panel(f"[bold green]DeFiSentinel[/] — Scanning {protocol}..."))
    pipeline = RiskPipeline()
    assessment = asyncio.run(pipeline.analyze(protocol))
    
    # Display
    color_map = {"critical": "red", "high": "yellow", "medium": "cyan", "low": "green", "safe": "dim"}
    color = color_map.get(assessment.risk_level, "white")
    
    console.print(f"\n[bold]Protocol:[/] {assessment.protocol}")
    console.print(f"[bold]Risk Score:[/] [{color}]{assessment.overall_score}/100[/]")
    console.print(f"[bold]Risk Level:[/] [{color}]{assessment.risk_level.upper()}[/]")
    console.print(f"[bold]Factors:[/] {len(assessment.factors)}")
    
    if assessment.factors:
        table = Table(title="Risk Factors")
        table.add_column("Severity", style="bold")
        table.add_column("Category")
        table.add_column("Title")
        table.add_column("Confidence")
        for f in assessment.factors[:10]:
            c = color_map.get(f.severity, "white")
            table.add_row(f"[{c}]{f.severity.upper()}[/]", f.category, f.title, f"{f.confidence:.0%}")
        console.print(table)

@cli.command()
def protocols():
    """List monitored protocols."""
    collector = DataCollectorAgent()
    table = Table(title="Monitored Protocols")
    table.add_column("Name")
    table.add_column("Chain")
    table.add_column("TVL", justify="right")
    table.add_column("Category")
    for p in collector.get_all_protocols():
        table.add_row(p.name, p.chain, f"${p.tvl/1e9:.1f}B", p.category)
    console.print(table)

@cli.command()
def tokens():
    """Show token usage statistics."""
    conn = get_db()
    rows = conn.execute(
        "SELECT agent_name, SUM(total_tokens) as t, COUNT(*) as calls FROM token_usage GROUP BY agent_name ORDER BY t DESC"
    ).fetchall()
    if not rows:
        console.print("[dim]No token usage recorded yet.[/]")
        return
    table = Table(title="Token Usage by Agent")
    table.add_column("Agent")
    table.add_column("Calls", justify="right")
    table.add_column("Total Tokens", justify="right")
    total = 0
    for r in rows:
        table.add_row(r["agent_name"], str(r["calls"]), f"{r['t']:,}")
        total += r["t"]
    table.add_row("[bold]TOTAL[/]", "", f"[bold]{total:,}[/]")
    console.print(table)

@cli.command()
def status():
    """System health check."""
    from .config import MIMO_API_KEY, MIMO_BASE_URL
    console.print(Panel("[bold green]DeFiSentinel Status[/]"))
    console.print(f"  API Key: {'✅ configured' if MIMO_API_KEY else '❌ missing'}")
    console.print(f"  Base URL: {MIMO_BASE_URL}")
    conn = get_db()
    runs = conn.execute("SELECT COUNT(*) as c FROM risk_assessments").fetchone()
    console.print(f"  Total scans: {runs['c']}")
