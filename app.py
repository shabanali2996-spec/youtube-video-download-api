from flask import Flask, request, jsonify
from pytubefix import YouTube
import os
import re
from urllib.parse import urlparse, parse_qs

app = Flask(__name__)

def extract_id(url):
    try:
        parsed = urlparse(url)
        if "youtu.be" in parsed.netloc:
            return parsed.path.replace("/", "")
        if "youtube.com" in parsed.netloc:
            return parse_qs(parsed.query)["v"][0]
        return None
    except:
        return None

def is_valid_url(url):
    return extract_id(url) is not None

@app.route("/video_info", methods=["POST"])
def video_info():
    data = request.get_json()
    url = data.get("url")

    if not url:
        return jsonify({"error": "URL is required"}), 400
    if not is_valid_url(url):
        return jsonify({"error": "Invalid YouTube URL"}), 400

    try:
        yt = YouTube(url)
        info = {
            "title": yt.title,
            "channel": yt.author,
            "length": yt.length,
            "views": yt.views,
            "thumbnail": yt.thumbnail_url,
            "publish_date": str(yt.publish_date),
        }
        return jsonify(info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/available_resolutions", methods=["POST"])
def available_res():
    data = request.get_json()
    url = data.get("url")

    if not url:
        return jsonify({"error": "URL missing"}), 400
    if not is_valid_url(url):
        return jsonify({"error": "Invalid YouTube URL"}), 400

    try:
        yt = YouTube(url)
        resolutions = sorted(
            list(
                set(
                    [s.resolution for s in yt.streams.filter(progressive=True, file_extension="mp4")]
                )
            )
        )

        return jsonify({"resolutions": resolutions})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/download", methods=["POST"])
def download_video():
    data = request.get_json()
    url = data.get("url")
    resolution = data.get("resolution", "720p")

    if not url:
        return jsonify({"error": "URL required"}), 400
    if not is_valid_url(url):
        return jsonify({"error": "Invalid YouTube URL"}), 400

    try:
        yt = YouTube(url)
        stream = yt.streams.filter(progressive=True, file_extension="mp4", resolution=resolution).first()

        if not stream:
            return jsonify({"error": "This resolution is not available"}), 404

        video_id = extract_id(url)
        save_dir = f"downloads/{video_id}"
        os.makedirs(save_dir, exist_ok=True)

        file_path = stream.download(output_path=save_dir)

        return jsonify({
            "message": "Download complete",
            "file_path": file_path
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
