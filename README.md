# wsb-bert: Sentiment analysis for r/WallStreetBets

Reads the comments of the r/WallStreetBets daily thread, "What Are Your Moves Tomorrow", finds the stocks people mention and labels each mention positive or negative.

## How it works

1. **Load** the daily thread from Reddit's public JSON endpoints and save it to `post.json`.
2. **Extract** tickers and company names from each comment with `gemma3` running in [Ollama](https://ollama.com).
3. **Validate** each extraction against the Nasdaq Trader symbol list in `nasdaq.txt`.
4. **Score** sentiment with [FinBERT](https://huggingface.co/ProsusAI/finbert).
5. **Filter** out neutral results and those with confidence of 0.75 or lower.

The thread is chosen from your computer's clock: before 16:00 on a weekday it uses today's date, and after 16:00 the next day's. Use US Eastern time for this to match market close.

## Requirements

- Python 3.11+
- Ollama with the `gemma3` model

```bash
ollama pull gemma3
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

FinBERT is downloaded from Hugging Face on the first run.

## Usage

With Ollama running, from the repository root:

```bash
python3 main.py
```

The script prints each ticker with its sentiment, then offers to show the matching comments.

## Limitations

- Validation is a text match against the whole symbol file, so some false positives get through.
- Only the comments returned in Reddit's first response are analyzed.
- A saved thread is reused as long as its title matches. Delete its contents by loading another day, or edit `load.py`, to fetch newer comments.
- There is no thread to find on Saturdays, on Sundays before 16:00, or after 16:00 on Fridays.
- Reddit may rate limit or block unauthenticated requests.

This is a learning project, not financial advice.
