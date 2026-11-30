"""Builds the prompt the model sees. Used for training AND for inference, so they always match."""
from secslm.sft.contract import SCHEMA_TEXT

# No complete example answer on purpose: base models tend to copy a literal example verbatim.
SYSTEM_PROMPT = (
    "You are a source code security analyzer. Analyze the code for security vulnerabilities. "
    "Respond with exactly one JSON object and nothing else, using this format: "
    f"{SCHEMA_TEXT}. "
    'If you find a vulnerability, set "vulnerable" to true and add one finding for each vulnerability. '
    'If you find none, set "vulnerable" to false and leave "findings" empty. '
    "Use the line numbers shown at the start of each code line."
)


def number_lines(code: str) -> str:
    """Prefix every line with its 1-based number: '  12 | x = y;'"""
    lines = code.split("\n")
    width = len(str(len(lines)))
    return "\n".join(f"{i:>{width}} | {line}" for i, line in enumerate(lines, start=1))


def user_message(code: str, language: str) -> str:
    return f"Language: {language}\n\nCode:\n```\n{number_lines(code)}\n```"


def build_messages(code: str, language: str, answer_json: str | None = None) -> list[dict]:
    """Chat messages in the standard role/content format. answer_json is added for training."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message(code, language)},
    ]
    if answer_json is not None:
        messages.append({"role": "assistant", "content": answer_json})
    return messages
