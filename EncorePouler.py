import tweepy, feedparser, requests, os, copy
from dotenv import load_dotenv

load_dotenv() 

AUTH_TOKEN = os.getenv("TWITTER_AUTH_TOKEN")
CT0 = os.getenv("TWITTER_CT0")
BEARER = "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"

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
    "Cookie": f"auth_token={AUTH_TOKEN}; ct0={CT0}",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
}

def upload_pouler():
    upload_url = "https://upload.x.com/i/media/upload.json"
    file_size = os.path.getsize("pouler.jpg")

    r_init = requests.post(
        upload_url,
        headers=HEADERS,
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
            headers=HEADERS,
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
        headers=HEADERS,
        params={
            "command": "FINALIZE",
            "media_id": media_id,
        },
        timeout=20,
    )
    r_fin.raise_for_status()
    return media_id

def tweetPouler(target_tweet_url):
    media_id = upload_pouler()
    payload = copy.deepcopy(PAYLOAD_TEMPLATE)
    payload["queryId"] = QUERY_ID
    payload["variables"]["tweet_text"] = target_tweet_url
    payload["variables"]["media"]["media_entities"][0]["media_id"] = media_id
    payload["variables"].pop("attachment_url", None)
    resp = requests.post(
        CREATE_TWEET_URL,
        headers={**HEADERS, "Content-Type": "application/json"},
        json=payload,
        timeout=20,
    )
    print("Status:", resp.status_code)
    data = resp.json()
    print("Réponse:", data)
    resp.raise_for_status()
    return data

tweetPouler()



# link = "https://fixupx.com/RappelConso/feed.xml"
# headers = {"User-Agent": "RappelPouletBot/1.0"}

# RCFeedRequest = requests.get(link, headers=headers, timeout=20.0)
# RCFeedRequest.raise_for_status()
# RCFeed = feedparser.parse(RCFeedRequest.content)


# if (!feed.bozo):
#     for tweet in feed.entries:
#         content = tweet.get("title")
#         if (content.find("poulet") != -1 or content.find("volaille") != -1):