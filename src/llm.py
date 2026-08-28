import os
import json

PROMPT = """You are an evidence-grounded sustainability decision assistant.
Explain the verified decision using ONLY the supplied structured evidence.
Do not invent costs, carbon values, research findings, probabilities, or technical facts.
If information is missing, explicitly state that it is unavailable.
Do not override the ML decision.
Explain disagreements between evidence sources."""

def _fallback_payload(result):
    p = result["profile"]
    ml = result["ml"]
    d = result["decision"]
    e = result["economic"]
    env = result["environmental"]
    life = result["lifecycle"]

    lines = [
        f"Final decision: {d['final_decision'].replace('_', ' ')}.",
        f"ML prediction: {ml['decision']} with {ml['confidence']:.2%} confidence.",
        f"Reason: {d['reason']}",
        f"Economic evidence: {e['signal']}. {e['explanation']}",
        f"Lifecycle evidence: {life['signal']}.",
        f"Environmental evidence: {env['explanation']}",
    ]
    if life["additional_lifetime"] is None:
        lines.append("Lifecycle evidence is unavailable for this profile.")
    return "\n\n".join(lines)

def fallback_explanation(result):
    return _fallback_payload(result)

def explain_with_claude(result):
    api_key = None
    try:
        import streamlit as st
        api_key = st.secrets.get("ANTHROPIC_API_KEY")
    except Exception:
        pass
    api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return _fallback_payload(result)

    try:
        from anthropic import Anthropic
        client = Anthropic(api_key=api_key)
        structured = {
            "profile": result["profile"],
            "ml": result["ml"],
            "economic": result["economic"],
            "lifecycle": result["lifecycle"],
            "environmental": result["environmental"],
            "final_decision": result["decision"],
            "research_evidence": result["evidence"],
        }
        msg = client.messages.create(
            model=os.getenv("CLAUDE_MODEL", "claude-3-5-haiku-latest"),
            max_tokens=700,
            system=PROMPT,
            messages=[{"role": "user", "content": json.dumps(structured, ensure_ascii=False, default=str)}],
        )
        return "".join(block.text for block in msg.content if getattr(block, "type", "") == "text")
    except Exception:
        return _fallback_payload(result)
