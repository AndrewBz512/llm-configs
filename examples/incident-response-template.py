"""
SecOps Incident Response Template
Uses deterministic LLM configuration for consistent security analysis
"""

import os
import json
from openai import OpenAI
from configs.secops_llm_config import load_config

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Load SecOps configuration
config = load_config("configs/secops-llm-config.yaml")

def analyze_security_log(log_data: str) -> dict:
    """
    Analyze security log using deterministic LLM configuration.
    
    Args:
        log_data: Raw security log data
        
    Returns:
        Structured analysis with IOCs, severity, and recommendations
    """
    
    # System prompt from config
    system_prompt = config["llm_config"]["system_prompt"]
    
    # User prompt
    user_prompt = f"""
    Analyze the following security log and provide structured analysis:
    
    {log_data}
    
    Return JSON with:
    - severity: "low" | "medium" | "high" | "critical"
    - iocs: List of indicators of compromise
    - false_positive_probability: 0.0-1.0
    - recommendations: List of actionable steps
    - confidence: 0.0-1.0
    """
    
    # Make API call with deterministic settings
    response = client.chat.completions.create(
        model=config["llm_config"]["model"],
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=config["llm_config"]["temperature"],
        top_p=config["llm_config"]["top_p"],
        max_tokens=config["llm_config"]["max_tokens"],
        response_format={"type": "json_object"}  # JSON mode
    )
    
    # Parse response
    analysis = json.loads(response.choices[0].message.content)
    
    return analysis

def main():
    """Example usage"""
    
    # Sample security log
    sample_log = """
    2024-01-15 14:32:11 [WARNING] Failed login attempt from 192.168.1.100
    2024-01-15 14:32:15 [WARNING] Failed login attempt from 192.168.1.100
    2024-01-15 14:32:20 [WARNING] Failed login attempt from 192.168.1.100
    2024-01-15 14:32:25 [ALERT] Multiple failed login attempts detected
    2024-01-15 14:32:30 [INFO] Account locked: user@example.com
    """
    
    # Analyze log
    result = analyze_security_log(sample_log)
    
    # Print structured output
    print(json.dumps(result, indent=2))
    
    # Example output:
    # {
    #   "severity": "high",
    #   "iocs": ["192.168.1.100", "user@example.com"],
    #   "false_positive_probability": 0.1,
    #   "recommendations": [
    #     "Block IP 192.168.1.100",
    #     "Review account user@example.com",
    #     "Enable MFA for affected accounts"
    #   ],
    #   "confidence": 0.95
    # }

if __name__ == "__main__":
    main()
