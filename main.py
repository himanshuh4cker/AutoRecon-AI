import typer
import os
import json
from pathlib import Path
from core.recon import run_subfinder, run_httpx, run_nuclei, Finding
from core.agent import PentestAgent
from core.report import ReportGenerator
from dataclasses import asdict

app = typer.Typer(help="AutoRecon-AI: Autonomous AI-powered penetration testing CLI tool.")

@app.callback()
def callback():
    """AutoRecon-AI CLI"""
    pass

@app.command()
def scan(
    target: str = typer.Option(..., "--target", help="The domain/IP to scan (e.g., example.com)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose error logging")
):
    """Run full orchestration on a target."""
    
    typer.echo(typer.style("WARNING: AutoRecon-AI is for authorized testing only.", fg=typer.colors.RED, bold=True))
    typer.echo("You must have explicit permission to scan the target.")
    
    confirmation = typer.prompt('Please type "I CONFIRM I AM AUTHORIZED TO TEST THIS TARGET" to proceed')
    
    if confirmation != "I CONFIRM I AM AUTHORIZED TO TEST THIS TARGET":
        typer.echo("Authorization not confirmed. Exiting.")
        raise typer.Exit()
        
    typer.echo(f"\nAuthorization confirmed. Starting reconnaissance on {target}...\n")
    
    # 1. Run Subfinder
    subdomains = run_subfinder(target)
    typer.echo(f"[+] Found {len(subdomains)} subdomains.")
    
    # 2. Run httpx
    alive_urls = run_httpx(subdomains)
    typer.echo(f"[+] Found {len(alive_urls)} alive endpoints.")
    
    # 3. Run Nuclei
    findings = run_nuclei(alive_urls)
    typer.echo(f"[+] Discovered {len(findings)} findings.")
    
    # Save the output
    output_dir = Path("output") / target
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / "recon.json"
    
    data_to_save = {
        "target": target,
        "subdomains": subdomains,
        "alive_urls": alive_urls,
        "findings": [asdict(f) for f in findings]
    }
    
    with open(output_file, "w") as f:
        json.dump(data_to_save, f, indent=4)
        
    typer.echo(f"\n[+] Reconnaissance completed. Findings saved to {output_file}")
    
    # Phase 2: AI Reasoning Agent
    typer.echo(f"\n[*] Initializing PentestAgent for {target}...")
    try:
        agent = PentestAgent(target=target)
        agent_log = agent.analyze(recon_data=data_to_save, max_loops=3)  # Keeping it to 3 loops for safety by default
        
        agent_output_file = output_dir / "agent_log.json"
        with open(agent_output_file, "w") as f:
            json.dump(agent_log, f, indent=4)
            
        typer.echo(f"[+] Agent reasoning completed. Log saved to {agent_output_file}")
    except ValueError as e:
        typer.echo(f"[-] {e}")
        typer.echo("[-] Skipping AI analysis due to missing API key.")
    except Exception as e:
        typer.echo(f"[-] An error occurred during AI analysis: {e}")
        
    # Phase 3: Report Generator
    typer.echo(f"\n[*] Initializing ReportGenerator for {target}...")
    try:
        report_generator = ReportGenerator(target=target, output_dir=output_dir)
        report_generator.generate_report()
    except Exception as e:
         typer.echo(f"[-] An error occurred during report generation: {e}")

if __name__ == "__main__":
    app()
