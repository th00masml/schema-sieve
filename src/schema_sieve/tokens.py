from functools import lru_cache


@lru_cache(maxsize=1)
def _encoder():
    import tiktoken
    return tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    try:
        return len(_encoder().encode(text))
    except Exception:
        return max(1, (len(text) + 3) // 4)
