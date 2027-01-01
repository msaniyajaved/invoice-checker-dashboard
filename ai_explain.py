"""Gen AI explanation of one invoice. Works without a key using a fixed sentence."""
import os

def simple_explanation(row):
    reason = row["issues"] or "no rule was broken"
    return (f"{row['invoice_no']} from {row['vendor']} has a risk score of "
            f"{row['risk_score']}/100. Reason: {reason}.")

def explain(row):
    if not os.getenv("ANTHROPIC_API_KEY"):
        return "Basic (no AI key): " + simple_explanation(row)
    try:
        import anthropic
        reply = anthropic.Anthropic().messages.create(
            model="claude-haiku-5-5",
            max_tokens=1000,
            messages=[{"role": "user", "content":
                "In 3 short, simple sentences, explain this invoice risk to a finance "
                "team and suggest what to check. Use only these facts: "
                + simple_explanation(row) + f" Amount: Rs {row['amount']}."}],
        )
        return "".join(b.text for b in reply.content if b.type == "text")
    except Exception as error:
        return f"AI call failed ({type(error).__name__}). " + simple_explanation(row)
