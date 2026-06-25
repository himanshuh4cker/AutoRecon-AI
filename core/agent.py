import os
import json
import time
from typing import List, Dict, Any
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

class PentestAgent:
    def __init__(self, target: str):
        self.target = target
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key or api_key == "your_api_key_here":
            raise ValueError("GROQ_API_KEY is not set or is invalid in .env file.")
        
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        
        self.system_prompt = """You are an expert autonomous security analysis assistant.
Your job is to analyze reconnaissance data from a penetration test and suggest the NEXT specific manual or automated test to run based on patterns in the findings.
You do NOT execute exploits. You act as a reasoning and triage agent.
Based on the current findings and previous conversation history, suggest a single new specific test. If no further testing is needed, state that in your reasoning.

You must respond strictly in JSON format matching the following schema.
Schema:
{
    "reasoning": "Explanation of why this specific test is recommended based on the data",
    "suggested_action": "The specific test or tool to run next",
    "target_detail": "The specific URL, subdomain, parameter, or endpoint to test",
    "risk_hypothesis": "The potential risk severity if the vulnerability exists (Critical, High, Medium, Low, Info)"
}"""

    def analyze(self, recon_data: Dict[str, Any], max_loops: int = 5) -> List[Dict[str, Any]]:
        """
        Runs the ReAct-style reasoning loop based on recon findings, up to max_loops times.
        """
        print(f"[*] Starting AI Reasoning Agent for {self.target} (up to {max_loops} loops)...")
        
        conversation_history = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Initial context injection
        user_prompt = (
            f"Here are the reconnaissance findings for {self.target}:\n"
            f"{json.dumps(recon_data, indent=2)}\n\n"
            "Analyze these findings. What is your first suggested action? Remember to respond strictly in JSON format."
        )
        
        agent_log = []
        
        for i in range(max_loops):
            print(f"  [+] Agent cycle {i+1}/{max_loops}...")
            conversation_history.append({"role": "user", "content": user_prompt})
            
            response_json = self._call_llm_with_retries(conversation_history)
            if not response_json:
                print("  [-] Agent failed to return valid JSON. Aborting further loops.")
                break
                
            agent_log.append(response_json)
            
            # Add assistant's response to history to maintain conversational context
            conversation_history.append({
                "role": "assistant",
                "content": json.dumps(response_json)
            })
            
            # Prepare the next prompt
            user_prompt = (
                "Based on the original findings and your previous suggestions, what is the NEXT "
                "different logical test to perform? If you feel all major attack vectors have been "
                "enumerated based on the current data, you can suggest 'No further actions'. "
                "Remember to respond strictly in JSON format."
            )
            
        print("[*] AI Reasoning Agent completed.")
        return agent_log

    def _call_llm_with_retries(self, messages: List[Dict[str, str]], retries: int = 3) -> Dict[str, Any]:
        """Calls Groq API with error handling, rate limit delays, and JSON parsing."""
        for attempt in range(retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    response_format={"type": "json_object"},
                    temperature=0.3,
                    max_tokens=1024
                )
                
                content = response.choices[0].message.content
                return json.loads(content)
                
            except json.JSONDecodeError:
                print(f"  [-] Attempt {attempt+1}/{retries}: Failed to decode JSON from response.")
            except Exception as e:
                error_str = str(e).lower()
                print(f"  [-] Attempt {attempt+1}/{retries}: API Error - {e}")
                
                if "rate limit" in error_str or "429" in error_str:
                    time.sleep(5)  # Backoff for rate limits
                elif attempt < retries - 1:
                    time.sleep(2)
        return {}

