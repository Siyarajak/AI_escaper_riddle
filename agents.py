
import os
from dataclasses import dataclass
from typing import Dict, Any
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

MODEL_NAME = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def _llm(temp: float = 0.4):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise ValueError("GROQ_API_KEY not set")
    return ChatGroq(api_key=key, model=MODEL_NAME, temperature=temp)

@dataclass
class AgentOutput:
    name: str
    content: str

def reasoning_agent(puzzle: str) -> AgentOutput:
    llm = _llm(0.7)
    prompt=f"""You are the Reasoning Agent.
Puzzle:
{puzzle}

Return:
Answer: <candidate>
Rationale: <one paragraph>"
"""
    r=llm.invoke(prompt)
    return AgentOutput("Reasoning Agent", r.content.strip())

def checking_agent(puzzle,cand,rat):
    llm=_llm(0.2)
    prompt=f"""Checking Agent:
PUZZLE:{puzzle}
CANDIDATE:{cand}
RATIONALE:{rat}

Return:
Verdict: ACCEPT or REJECT
Reason: <short>
Corrected: <answer>"
"""
    r=llm.invoke(prompt)
    return AgentOutput("Checking Agent", r.content.strip())

def explanation_agent(puzzle,final):
    llm=_llm(0.5)
    prompt=f"""Explanation Agent:
Explain step‑by‑step how FINAL ANSWER fits.

Puzzle:{puzzle}
Final:{final}"
"""
    r=llm.invoke(prompt)
    return AgentOutput("Explanation Agent", r.content.strip())

def run_pipeline(puzzle:str)->Dict[str,Any]:
    R=reasoning_agent(puzzle).content
    cand="Unknown"; rat=""
    for line in R.splitlines():
        if line.lower().startswith("answer:"): cand=line.split(":",1)[1].strip()
        if line.lower().startswith("rationale:"): rat=line.split(":",1)[1].strip()

    C=checking_agent(puzzle,cand,rat).content
    verdict="ACCEPT"; corrected=cand
    for line in C.splitlines():
        if line.lower().startswith("verdict:"): verdict=line.split(":",1)[1].strip()
        if line.lower().startswith("corrected:"): corrected=line.split(":",1)[1].strip()

    final = corrected if verdict!="ACCEPT" else cand
    E=explanation_agent(puzzle,final).content

    return {"reasoning":R,"checking":C,"final_answer":final,"explanation":E}
