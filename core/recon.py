import subprocess
import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Dict, Any

@dataclass
class Finding:
    tool: str
    target: str
    type: str
    severity: str
    description: str
    raw_output: str
    timestamp: str

def run_subfinder(domain: str) -> List[str]:
    """Runs subfinder and returns a list of discovered subdomains."""
    print(f"[*] Running Subfinder on {domain}...")
    try:
        # Run subfinder. Assuming tool is in PATH.
        result = subprocess.run(
            ["subfinder", "-d", domain, "-silent"],
            capture_output=True,
            text=True,
            check=False
        )
        
        subdomains = []
        for line in result.stdout.strip().split("\n"):
            if line:
                 subdomains.append(line.strip())
        return subdomains
    except FileNotFoundError:
        print("[-] subfinder not found in PATH. Please install it.")
        return []
    except Exception as e:
        print(f"[-] Error running subfinder: {e}")
        return []

def run_httpx(subdomains: List[str]) -> List[str]:
    """Runs httpx to find alive domains and returns URLs."""
    if not subdomains:
        return []
        
    print(f"[*] Running httpx on {len(subdomains)} subdomains...")
    try:
        input_data = "\n".join(subdomains)
        
        import shutil
        import sys
        
        # Determine the correct path to the httpx go binary
        go_path_httpx = os.path.expanduser("~/go/bin/httpx")
        
        # If it's in the go/bin path directly
        if os.path.exists(go_path_httpx):
            tool_name = go_path_httpx
        else:
            # If for some reason it's somewhere else but in the path
            tool_name = "httpx"
            
        print(f"  [DEBUG] Selected httpx path: {tool_name}")
        
        # Standard httpx pipeline check
        result = subprocess.run(
            [tool_name, "-silent", "-no-color"],
            input=input_data,
            capture_output=True,
            text=True,
            check=False
        )
        
        if result.returncode != 0:
            print(f"  [-] httpx unexpectedly failed. Error output:\n{result.stderr}")
            return []
            
        alive_urls = []
        for line in result.stdout.strip().split("\n"):
            if line:
                alive_urls.append(line.strip())
        return alive_urls
    except FileNotFoundError:
        print("[-] httpx not found in PATH. Please install it.")
        return []
    except Exception as e:
        print(f"[-] Error running httpx: {e}")
        return []

def run_nuclei(urls: List[str]) -> List[Finding]:
    """Runs nuclei on a list of alive URLs and returns Findings."""
    if not urls:
        return []

    print(f"[*] Running nuclei on {len(urls)} URLs...")
    findings = []
    try:
        input_data = "\n".join(urls)
        result = subprocess.run(
            ["nuclei", "-silent", "-jsonl", "-no-color"],
            input=input_data,
            capture_output=True,
            text=True,
            check=False
        )
        
        for line in result.stdout.strip().split("\n"):
            if not line:
                continue
            try:
                data = json.loads(line)
                finding = Finding(
                    tool="nuclei",
                    target=data.get("matched-at", ""),
                    type=data.get("info", {}).get("name", "Unknown"),
                    severity=data.get("info", {}).get("severity", "info"),
                    description=data.get("info", {}).get("description", ""),
                    raw_output=line,
                    timestamp=datetime.now().isoformat()
                )
                findings.append(finding)
            except json.JSONDecodeError:
                continue
                
        return findings
    except FileNotFoundError:
        print("[-] nuclei not found in PATH. Please install it.")
        return findings
    except Exception as e:
        print(f"[-] Error running nuclei: {e}")
        return findings
