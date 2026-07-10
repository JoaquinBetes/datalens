def estimate_tokens(text: str) -> int:
    """Estimación práctica: ~4 caracteres ≈ 1 token."""
    return max(1, len(text) // 4)


def token_savings(raw_tokens: int, context_tokens: int) -> dict:
    saved = max(0, raw_tokens - context_tokens)
    pct = round(100 * saved / raw_tokens, 1) if raw_tokens else 0.0
    return {
        "raw_tokens_estimate": raw_tokens,
        "context_tokens": context_tokens,
        "saved_tokens": saved,
        "saved_pct": pct,
    }