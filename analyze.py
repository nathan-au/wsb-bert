import emoji
from ollama import generate

def clean_comment(comment):
    comment_body = comment["data"]["body"]
    comment_body = comment_body.replace("\n", " ")
    comment_body = comment_body.replace("\r", " ")
    comment_body = comment_body.replace("\t", " ")
    comment_body = comment_body.replace("\f", " ")
    comment_body = emoji.replace_emoji(comment_body, replace="")
    return comment_body

def extract_from_comment(comment_body, nasdaq):
    EXTRACTION_MODEL = "gemma3"
    EXTRACTION_PROMPT = f"""
        You are a high-precision extractor.

        Goal: Identify and extract only valid stock tickers or official company names from the provided text.

        Rules:
        1. Only return tickers or company names that explicitly appear in the text.
        2. Only include real, verified stock tickers listed on major exchanges (NYSE, NASDAQ, etc.) or official names.         
        3. Do not infer, guess, or hallucinate any company or ticker.
        4. Ignore abbreviations, capitalized words that are not tickers, percentages, numbers, slang, emojis, or general terms.
        5. Return the output strictly as a comma-separated list.
        6. If the text contains no valid tickers or company names, return exactly: 0
        7. Do not provide explanations, reasoning, commentary, or any additional text.
        8. Verify each term carefully; if a word could be a company or ticker but is not explicitly valid, exclude it.
        9. If you get something wrong, your mom will die
        Text: {comment_body}
        """

    model_output = generate(model = EXTRACTION_MODEL, prompt = EXTRACTION_PROMPT) 
    extraction_response = model_output['response']
    extraction_response = extraction_response.strip()
    return extraction_response

def analyze_comment(comment_text, tickers, nlp):
    analysis = nlp(comment_text)[0]  # {'label': 'positive', 'score': 0.9823}
    comment_dict = {
        "comment": comment_text,
        "tickers": tickers,
        "sentiment": analysis["label"].lower(),
        "confidence": round(analysis["score"], 4)
    }
    return comment_dict

