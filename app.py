from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# Store your access token in an environment variable for safety
ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")  
BASE_URL = "https://graph.facebook.com/v23.0"

@app.route("/search_hashtag", methods=["GET"])
def search_hashtag():
    hashtag = request.args.get("q")
    user_id = request.args.get("user_id")  # Business IG User ID
    
    if not hashtag or not user_id:
        return jsonify({"error": "Missing hashtag or user_id"}), 400

    # Step 1: Get the hashtag ID
    hashtag_url = f"{BASE_URL}/ig_hashtag_search"
    params = {
        "user_id": user_id,
        "q": hashtag,
        "access_token": ACCESS_TOKEN
    }
    hashtag_res = requests.get(hashtag_url, params=params).json()

    if "error" in hashtag_res:
        return jsonify(hashtag_res), 400

    try:
        hashtag_id = hashtag_res["data"][0]["id"]
    except (KeyError, IndexError):
        return jsonify({"error": "No hashtag found"}), 404

    # Step 2: Get recent media for the hashtag
    media_url = f"{BASE_URL}/{hashtag_id}/recent_media"
    params = {
        "user_id": user_id,
        "fields": "id,caption,permalink,media_type,media_url,timestamp",
        "access_token": ACCESS_TOKEN
    }
    media_res = requests.get(media_url, params=params).json()

    return jsonify(media_res)


if __name__ == "__main__":
    app.run(debug=True)
