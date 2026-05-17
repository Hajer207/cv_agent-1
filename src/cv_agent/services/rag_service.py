from pathlib import Path
import re

# Project root: CV-Agent-main
ROOT_DIR = Path(__file__).resolve().parents[3]
JOB_DESCRIPTION_PATH = ROOT_DIR / "data" / "job_description" / "data_analyst_job_description.txt"


def load_job_description() -> str:
    """Load the real job description used as the RAG knowledge source."""
    if not JOB_DESCRIPTION_PATH.exists():
        return ""
    return JOB_DESCRIPTION_PATH.read_text(encoding="utf-8")


def _tokenize(text: str) -> set[str]:
    """Simple tokenizer for lightweight retrieval without extra libraries."""
    return set(re.findall(r"[a-zA-Z0-9+#.]+", text.lower()))


def retrieve_job_context(question: str, max_lines: int = 12) -> str:
    """
    Lightweight RAG retriever.
    It searches the real job description and returns the most relevant lines
    based on the HR question. If no line matches, it returns the first part
    of the job description as fallback context.
    """
    job_description = load_job_description()
    if not job_description:
        return "No job description file was found."

    question_words = _tokenize(question)
    lines = [line.strip() for line in job_description.splitlines() if line.strip()]

    scored_lines = []
    for line in lines:
        line_words = _tokenize(line)
        score = len(question_words.intersection(line_words))
        if score > 0:
            scored_lines.append((score, line))

    if scored_lines:
        scored_lines.sort(key=lambda item: item[0], reverse=True)
        selected_lines = [line for _, line in scored_lines[:max_lines]]
        return "\n".join(selected_lines)

    return job_description[:2500]
