# AutoRecon-AI 🤖🛡️

**AutoRecon-AI** is an autonomous, AI-powered penetration testing orchestration CLI. Designed for bug bounty hunters, ethical hackers, and security engineers, it bridges the gap between raw reconnaissance data and strategic attack lifecycle planning. 

Instead of manually sifting through hundreds of subdomains and nuclei templates, AutoRecon-AI pipes the output of industry-standard security tools directly into a ReAct-style Large Language Model (LLM). The LLM analyzes the attack surface, generates vulnerability hypotheses, and provides a strategic, step-by-step checklist of what to test next.

### Key Features
- **Automated Reconnaissance Pipeline**: Seamlessly cascades inputs from `subfinder` into `httpx` and `nuclei`.
- **AI Triage Agent**: Uses the Groq API (Llama-3 70b) to act as a reasoning agent. It doesn't just print data; it tells you *why* an endpoint matters and *what* specific tool to use against it next.
- **Markdown Reporting**: Automatically aggregates JSON results into clean, executive-ready Markdown tables and logic chains.
- **Fail-Safe Authorization**: Built-in CLI guardrails require explicit legal confirmation before executing any network requests.
- **Safe & Passive**: The AI acts purely as a strategic advisor. It will never autonomously execute exploits or destructive payloads.

## Architecture
```mermaid
graph TD;
    A[User CLI] -->|Target Domain| B(Recon Engine);
    B -->|Subfinder| C{Subdomains};
    C -->|httpx| D{Alive URLs};
    D -->|Nuclei| E[Vuln Findings];
    E --> F((JSON Storage));
    F --> G[Pentest Agent - LLM];
    G -->|Reasoning Loop| H((Agent Log JSON));
    F --> I[Report Generator];
    H --> I;
    I --> J(report.md);
```

## Setup & Installation

### 1. Python Environment
Create a virtual environment and install the orchestrator's dependencies:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Environment Variables
Copy the example environment file and add your Groq API key:
```bash
cp .env.example .env
```
*(Need an API key? You can sign up for free and generate one at [https://console.groq.com/keys](https://console.groq.com/keys))*

Open the `.env` file and enter your key:
```text
GROQ_API_KEY=gsk_your_actual_key_here
```

### 3. Install Core Security Dependencies
This tool relies on ProjectDiscovery's open-source suite. Install Go:
```bash
# On Ubuntu/Debian
sudo apt update
sudo apt install golang-go
```

Install the required security tools via Go:
```bash
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
```

Ensure your Go `bin` directory is in your system `PATH`:
```bash
export PATH=$PATH:~/go/bin
```
*(Note: The Go installation places binaries in `~/go/bin`. Since the Python package `httpx` creates a conflict, ProjectDiscovery's `httpx` must be executed from this path. The code automatically resolves this if `~/go/bin` is in your `PATH`.)*

## Usage
Run the tool against an authorized target:

```bash
python main.py scan --target example.com
```

### CLI Pipeline Flow
1. **Confirmation**: You must type `"I CONFIRM I AM AUTHORIZED TO TEST THIS TARGET"`.
2. **Recon Phase**: Subfinder finds domains -> httpx probes for alive web servers -> nuclei scans for low-hanging fruit. Raw data saves to `output/{target}/recon.json`.
3. **AI Reasoning Phase**: The LLM reads the recon data and iterates through a ReAct loop to generate actionable next steps. Output saves to `output/{target}/agent_log.json`.
4. **Reporting**: A formatted `report.md` is generated in the target's output directory.

### Global Options
- `--verbose` / `-v`: Enable detailed debug logging of subprocesses and absolute binary paths.

## ⚠️ Legal & Ethical Use
**This tool is strictly for educational purposes, portfolio demonstration, and authorized security testing.** 

It does not exploit vulnerabilities autonomously—it acts as an intelligence aggregator and triage assistant. **You must have explicit, written permission from the target before running this tool.** The developers hold no responsibility for misuse or damage caused by running this software against unauthorized systems.

