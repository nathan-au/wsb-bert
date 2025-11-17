import requests
import json

def build_search_query(search_date):
    search_month = search_date.strftime("%B")
    search_day = search_date.day
    search_year = search_date.year

    search_query = "What Are Your Moves Tomorrow, " + search_month + " " + str(search_day) + ", " + str(search_year)
    
    return search_query

def is_post_loaded(search_query):

    with open('post.json', 'r') as f:
        post = json.load(f)

    loaded_post_title = post[0]["data"]["children"][0]["data"]["title"]

    if (loaded_post_title == search_query):
        return True
    else:
        return False

def search_for_post(search_query):

    search_url = "https://www.reddit.com/r/wallstreetbets/search/.json?q=" + search_query
    HEADERS = {"User-Agent": "WSBSentimentAnalyzer/1.0 by u-NathanAu_"}
    search_response = requests.get(search_url, headers = HEADERS)
    search_response_json = search_response.json()

    first_search_result = search_response_json["data"]["children"][0]["data"]["url"]

    return first_search_result

def get_post_json(first_search_result):

    post_url = first_search_result + ".json?sort=confidence"

    HEADERS = {"User-Agent": "WSBSentimentAnalyzer/1.0 by u-NathanAu_"} #headers so that reddit wont get mad
    post_response = requests.get(post_url, headers = HEADERS)
    post_json = post_response.json()
    return post_json

