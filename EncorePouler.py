import tweepy, feedparser, requests, random, os, copy, sys, time
from dotenv import load_dotenv
import bs4
from urllib.parse import urlparse
from x_client_transaction import ClientTransaction
from x_client_transaction.utils import (
    generate_headers,
    get_ondemand_file_url,
    handle_x_migration,
)

processedIds = []
load_dotenv()

AUTH_TOKEN = os.getenv("TWITTER_AUTH_TOKEN")
CT0 = os.getenv("TWITTER_CT0")
BEARER = "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"
TWID = os.getenv("TWITTER_TWID")

QUERY_ID = "l4hk8uVGvR-a8kzQ4nOhPA"
CREATE_TWEET_URL = f"https://x.com/i/api/graphql/{QUERY_ID}/CreateTweet"

PAYLOAD_TEMPLATE =  {"variables":{
                        "tweet_text":"",
                        "attachment_url":"",
                        "media":{
                            "media_entities":[{"media_id":"","tagged_users":[]}],
                            "possibly_sensitive":False
                        },
                        "semantic_annotation_ids":[],
                        "disallowed_reply_options":None,
                        "semantic_annotation_options":{
                            "source":"Profile"
                        }
                    },
                    "features":{
                        "premium_content_api_read_enabled":False,
                        "communities_web_enable_tweet_community_results_fetch":True,
                        "c9s_tweet_anatomy_moderator_badge_enabled":True,
                        "responsive_web_grok_analyze_button_fetch_trends_enabled":False,
                        "responsive_web_grok_analyze_post_followups_enabled":True,
                        "rweb_cashtags_composer_attachment_enabled":True,
                        "responsive_web_jetfuel_frame":True,
                        "rweb_sports_post_context_enabled":True,
                        "x_elections_post_context_enabled":True,
                        "responsive_web_grok_share_attachment_enabled":True,
                        "responsive_web_grok_annotations_enabled":True,
                        "responsive_web_edit_tweet_api_enabled":True,
                        "rweb_conversational_replies_downvote_enabled":False,
                        "graphql_is_translatable_rweb_tweet_is_translatable_enabled":True,
                        "view_counts_everywhere_api_enabled":True,
                        "longform_notetweets_consumption_enabled":True,
                        "responsive_web_twitter_article_tweet_consumption_enabled":True,
                        "content_disclosure_indicator_enabled":True,
                        "content_disclosure_ai_generated_indicator_enabled":True,
                        "responsive_web_grok_show_grok_translated_post":True,
                        "responsive_web_grok_analysis_button_from_backend":True,
                        "post_ctas_fetch_enabled":True,
                        "longform_notetweets_rich_text_read_enabled":True,
                        "longform_notetweets_inline_media_enabled":False,
                        "profile_label_improvements_pcf_label_in_post_enabled":True,
                        "responsive_web_profile_redirect_enabled":True,
                        "rweb_tipjar_consumption_enabled":False,
                        "verified_phone_label_enabled":False,
                        "responsive_web_nested_quote_preview_enabled":True,
                        "articles_preview_enabled":True,
                        "rweb_cashtags_enabled":True,
                        "responsive_web_grok_community_note_auto_translation_is_enabled":True,
                        "freedom_of_speech_not_reach_fetch_enabled":True,
                        "standardized_nudges_misinfo":True,
                        "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled":True,
                        "responsive_web_grok_image_annotation_enabled":True,
                        "responsive_web_grok_imagine_annotation_enabled":True,
                        "responsive_web_made_on_x_label_enabled":False,
                        "responsive_web_graphql_timeline_navigation_enabled":True
                    },
                    "queryId":""
                }

HEADERS = {
    "Authorization": f"Bearer {BEARER}",
    "x-csrf-token": CT0,
    "x-twitter-auth-type": "OAuth2Session",
    "x-twitter-active-user": "yes",
    "x-twitter-client-language": "fr",
    "Accept": "*/*",
    "Accept-Language": "fr,fr-FR;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://x.com",
    "Referer": "https://x.com/",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "Cookie": f"auth_token={AUTH_TOKEN}; ct0={CT0}; twid={TWID}",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
}

tx_session = None
client_tx = None

def init_client_transaction():
    global tx_session, client_tx
    tx_session = requests.Session()
    tx_session.headers.update(generate_headers())
    if AUTH_TOKEN and CT0:
        tx_session.cookies.set("auth_token", AUTH_TOKEN, domain=".x.com")
        tx_session.cookies.set("ct0", CT0, domain=".x.com")
    if TWID:
        tx_session.cookies.set("twid", TWID, domain=".x.com")

    soup = handle_x_migration(tx_session)
    if not isinstance(soup, bs4.BeautifulSoup):
        soup = bs4.BeautifulSoup(soup.content, "html.parser")

    ondemand_url = get_ondemand_file_url(response=soup)
    if not ondemand_url:
        raise RuntimeError("Impossible de trouver l'URL ondemand dans la page X")

    ondemand_resp = tx_session.get(ondemand_url, timeout=20)
    ondemand_resp.raise_for_status()

    client_tx = ClientTransaction(soup, ondemand_resp.text)

def build_tx_headers(url, method="POST", extra_headers=None):
    global client_tx
    if client_tx is None:
        init_client_transaction()
    path = urlparse(url).path
    try:
        tx_id = client_tx.generate_transaction_id(method=method, path=path)
    except Exception:
        init_client_transaction()
        tx_id = client_tx.generate_transaction_id(method=method, path=path)

    headers = dict(HEADERS)
    if extra_headers:
        headers.update(extra_headers)
    headers["x-client-transaction-id"] = tx_id
    return headers

TEXTES = [
    "Encore du pouler 💀",
    "Alerte pouler 🚨",
    "Le pouler encore et toujours 🙏",
    "Nouveau rappel pouler 😭",
]

def uploadPouler():
    upload_url = "https://upload.x.com/i/media/upload.json"
    file_size = os.path.getsize("pouler.jpg")

    r_init = requests.post(
        upload_url,
        headers=build_tx_headers(upload_url, "POST"),
        params={
            "command": "INIT",
            "total_bytes": file_size,
            "media_type": "image/jpeg",
            "media_category": "tweet_image",
        },
        timeout=20,
    )
    r_init.raise_for_status()
    media_id = r_init.json()["media_id_string"]

    with open("pouler.jpg", "rb") as f:
        r_append = requests.post(
            upload_url,
            headers=build_tx_headers(upload_url, "POST"),
            params={
                "command": "APPEND",
                "media_id": media_id,
                "segment_index": 0,
            },
            files={"media": f},
            timeout=20,
        )
        r_append.raise_for_status()

    r_fin = requests.post(
        upload_url,
        headers=build_tx_headers(upload_url, "POST"),
        params={
            "command": "FINALIZE",
            "media_id": media_id,
        },
        timeout=20,
    )
    r_fin.raise_for_status()
    return media_id

def tweetPouler(target_tweet_url):
    mediaId = uploadPouler()
    payload = copy.deepcopy(PAYLOAD_TEMPLATE)
    payload["queryId"] = QUERY_ID
    payload["variables"]["tweet_text"] = f"{random.choice(TEXTES)}\n{target_tweet_url}"
    payload["variables"]["media"]["media_entities"][0]["media_id"] = mediaId
    payload["variables"].pop("attachment_url", None)
    resp = requests.post(
        CREATE_TWEET_URL,
        headers=build_tx_headers(CREATE_TWEET_URL, "POST", {"Content-Type": "application/json"}),
        json=payload,
        timeout=20,
    )
    data = resp.json()
    # print("Status:", resp.status_code, "| Réponse:", data)
    # resp.raise_for_status()

    tweet_result = data.get("data", {}).get("create_tweet", {}).get("tweet_results", {})
    if not tweet_result:
        print(f"Tweet bloqué par X : {data.get('errors')}")
        return false
    # else
    processedIds.append(target_tweet_url[33:])
    writeIdsFile()
    return true

FILE_NAME = "processed_tweets.txt"

def readIdsFile():
    global processedIds
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            raw = f.read().splitlines()
        processedIds = [line.strip() for line in raw if line.strip()]
    except FileNotFoundError:
        with open(FILE_NAME, "x", encoding="utf-8"):
            pass
        processedIds = []

def writeIdsFile():
    global processedIds
    clean_ids = [item.strip() for item in processedIds if item.strip()]
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        f.write("\n".join(clean_ids) + ("\n" if clean_ids else ""))

def cleanIdsFile(rssList):
    global processedIds
    index = 0
    for tweet in rssList:
        id = tweet.get("link")[33:]
        if id == "" or id not in processedIds:
            print(f"deleting '{id}' from the processed list")
            processedIds.pop(index)
        index += 1

def checkTweet(tweetContent, tweetId):
    global processedIds
    KEY_WORDS = ("poulet", "volaille", "poulets", "volailles")
    content = (tweetContent or "").lower()
    if any(mot in content for mot in KEY_WORDS):
        for id in processedIds:
            if id == tweetId:
                print(id, "déjà cité...")
                return False
        return True
    return False

def time_calculation(time_in_seconds):
    days = time_in_seconds // 86400
    hours = (time_in_seconds - (86400 * days)) // 3600
    minutes = (time_in_seconds - (86400 * days) - (3600 * hours)) // 60
    seconds = time_in_seconds - (86400 * days) - (3600 * hours) - (60 * minutes)
    if days == 0 and hours == 0:
        if seconds < 10:
            seconds = f"0{seconds}"
        return f'{minutes} min {seconds} sec'
    elif days == 0:
        return f'{hours}h {minutes}min'
    else:
        return f'{days}d {hours}h {minutes}min'

def wait(seconds):
    for remaining_seconds in range(seconds):
        sys.stdout.write(f"\033[90mTime remaining : {time_calculation(seconds - remaining_seconds)}\033[0m                                              ")
        sys.stdout.write("\r")
        sys.stdout.flush()
        time.sleep(1)
    sys.stdout.write("\r                                              \r")
    sys.stdout.flush()

if __name__ == "__main__":
    print("\033[1;96mEncorePoulerBot v1.0\033[0m")
    link = "https://fixupx.com/RappelConso/feed.xml"
    fixup_headers = {"User-Agent": "EncorePoulerBot/1.0"}
    nbCycles = 0
    start_time = time.time()

    while (True):
        readIdsFile()
        try:
            print("\n\033[93mCollecting RSS feed...\033[0m")
            RCFeedRequest = requests.get(link, headers=fixup_headers, timeout=20.0)
        except requests.RequestException as e:
            print(f"\033[1;91mError: {e}, while retrieving RSS feed, next try in 5s...\033[0m")
            wait(5)
            continue
        
        tweetFound = false
        if RCFeedRequest.ok:
            print("\033[1;92mRSS link successfully retrieved\033[0m")
            RCFeed = feedparser.parse(RCFeedRequest.content)
            if not RCFeed.bozo:
                for tweet in RCFeed.entries:
                    tweetLink = tweet.get("link")
                    tweetId = tweetLink[33:]
                    if checkTweet(tweet.get("title"), tweetId):
                        tweetSuccess = tweetPouler(tweetLink)
                        tweetFound = true
                        print(f'\033[1;96m\033[1mFound tweet {tweetId}"\033[0m, successfully retweeted')
                if not tweetFound:
                    print(f'\033[90mNo new tweet found\033[0m')
                nbCycles += 1
                print(f"\033[4m\n{nbCycles} cycles made\033[0m")
                print("Total run time :", time_calculation(round((time.time() - start_time))))
                print("Wating 10mn before the next request...")
                wait(600)
            else:
                print(f"\033[1;91mError while parsing the RSS feed, retrying in 10s...\033[0m")
                wait(10)
        else:
            print(f"\033[1;91mError while retrieving the RSS feed (Status : {RCFeedRequest.status_code}), retrying in 10s...\033[0m")
            wait(10)