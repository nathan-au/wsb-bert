from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
from tqdm import tqdm
import json
from analyze import clean_comment, extract_from_comment, analyze_comment
from load import is_post_loaded, build_search_query, search_for_post, get_post_json
from datetime import datetime, time, timedelta
import sys

current_datetime = datetime.now()
current_date = current_datetime.date()
current_time = current_datetime.time()

MARKET_CLOSE = time(16, 0)


day_of_the_week = current_date.weekday()
next_date = current_date + timedelta(days = 1)

if (day_of_the_week <= 4): #weekdays
    if (current_time < MARKET_CLOSE): #before market close so use today's post
        search_date = current_date

    elif (current_time > MARKET_CLOSE): #after market close so use tomorrow's post
        search_date = next_date
        
elif (day_of_the_week == 5):
    print("\nError: No r/WallStreetBets post found for today (Saturday) or tomorrow (Sunday).\n")
    sys.exit(0)


elif (day_of_the_week == 6):
    if (current_time < MARKET_CLOSE):
        print("\nError: The r/WallStreetBets post for tomorrow (Monday) is not yet available.\n")
        sys.exit(0)

    elif (current_time > MARKET_CLOSE):
        search_date = next_date

search_query = build_search_query(search_date)

if (is_post_loaded(search_query)):
    print("\nThe r/WallStreetBets post \"" + search_query + "\" is loaded in post.json")
else:
    first_search_result = search_for_post(search_query)
    post_json = get_post_json(first_search_result)

    with open('post.json', 'w') as f:
        json.dump(post_json, f)

    print("\nThe r/WallStreetBets post \"" + search_query + "\" has been loaded into post.json")

with open('post.json', 'r') as f:
    post_json = json.load(f)

with open('nasdaq.txt', 'r') as f:
    nasdaq = f.read()

comments = post_json[1]["data"]["children"]
comments.pop(-1)
# comments = comments[:50]

post_title = post_json[0]["data"]["children"][0]["data"]["title"]
print("\nSentiment Analysis for \"" + post_title + "\" on r/WallStreetBets")

valid_comments = []

print("\nValidating " + str(len(comments)) + " comments:")
for comment in tqdm(comments):
    comment_body = clean_comment(comment)
    extraction_response = extract_from_comment(comment_body, nasdaq)
    
    if (extraction_response != "0"):

        extraction_response_tickers = []
        for ticker in extraction_response.split(","):
            extraction_response_tickers.append(ticker.strip())

        for extraction_response_ticker in extraction_response_tickers:

            if (extraction_response_ticker in nasdaq): 
                valid_comments.append((comment_body, extraction_response_ticker))

# model_name = "yiyanghkust/finbert-tone"
model_name = "ProsusAI/finbert"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)
nlp = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)

print("Analyzing " + str(len(valid_comments)) + " comments:")
results = []
for comment_text, tickers in tqdm(valid_comments):
    comment_dict = analyze_comment(comment_text, tickers, nlp)
    results.append(comment_dict)

print("Filtering " + str(len(results)) + " comments:")
filtered_results = []
for result in tqdm(results):
    if (result["confidence"] > 0.75 and result["sentiment"] != "neutral"):
        filtered_results.append(result)

print("\nResults Summary")
print("-----------------------")
for filtered_result in filtered_results:
    print(filtered_result["tickers"] + " = " + filtered_result["sentiment"])
print("-----------------------")

show_full_results = input("\nShow full results? (y/n): ")
if (show_full_results.lower() == "y"):
    print("\nFull Analysis Results")
    for filtered_result in filtered_results:
        print("====================================================================")
        print("Ticker: " + filtered_result["tickers"])
        print("\tSentiment: " + filtered_result["sentiment"])
        print("\t\tComment: " + filtered_result["comment"])
    print("====================================================================")
    
print("\nThank you for using WSB-BERT.\n")