#!/usr/bin/env python3
"""
ReliefOps — Single-Command Flood Relief Operations Agent
Usage (exact same command for initial message pack AND every live update):
    python relief_agent.py <path_to_message_file.txt>
"""
import sys
from pathlib import Path

from src.engine import ReliefOpsEngine
from src.exporter import render_plan_text
from src.tracer import TraceLogger


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python relief_agent.py <message_file.txt>")
        return 1

    file_path = Path(sys.argv[1])
    if not file_path.exists():
        print(f"File not found: {file_path}")
        return 1

    engine = ReliefOpsEngine(output_dir=Path("output"))
    result = engine.ingest_file(file_path)

    plan = result["plan"]
    kpi = plan["summary_kpis"]
    tracer = TraceLogger.from_dict(result["trace"])

    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich.table import Table

        console = Console()
        console.print(
            Panel.fit(
                f"[bold cyan]ReliefOps[/bold cyan] | Run: [bold yellow]{result['run_label']}[/bold yellow] | "
                f"Elapsed: {result['elapsed_sec']}s | Checks Passed: "
                f"{'[bold green]ALL PASSED[/bold green]' if kpi['all_checks_passed'] else '[bold red]ATTENTION NEEDED[/bold red]'}",
                border_style="cyan",
            )
        )
        tbl = Table(title="Operation Summary", show_header=True, header_style="bold magenta")
        tbl.add_column("Metric")
        tbl.add_column("Value", justify="right")
        tbl.add_row("Resolved Families / People", f"{kpi['families']} families ({kpi['people']} people)")
        tbl.add_row("Total Rations", f"{kpi['total_ration_kg']:,.0f} kg")
        tbl.add_row("Budget / Spent / Remaining", f"Rs {kpi['total_budget']:,.0f} / Rs {kpi['total_spent']:,.0f} / Rs {kpi['total_remaining']:,.0f}")
        gt = result["trace"]["grand_totals"]
        tbl.add_row("Grand Total Tokens (Model-Reported)", f"{gt['total_tokens']:,} ({gt['calls']} calls)")
        console.print(tbl)
    except ImportError:
        pass

    print("\n" + render_plan_text(plan, result["message_audit"]))
    print(tracer.render_text())
    print(f"\nSaved judge-ready plan & trace to: {result['export_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
