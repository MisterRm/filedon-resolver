from flask import Flask, jsonify, request
import requests
import json
import re

app = Flask(__name__)

def get_filedon_mp4(embed_url):
    try:
        r = requests.get(embed_url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }, timeout=10)

        if r.status_code != 200:
            return None, "Failed to fetch embed page"

        # Extract JSON dari data-page attribute
        match = re.search(r'data-page="([^"]+)"', r.text)
        if not match:
            return None, "data-page not found"

        # Decode HTML entities
        json_str = match.group(1)
        json_str = json_str.replace('&quot;', '"').replace('&#039;', "'").replace('&amp;', '&')

        data = json.loads(json_str)
        props = data.get('props', {})

        mp4_url = props.get('url')
        filename = props.get('files', {}).get('name', 'video.mp4')

        if not mp4_url:
            return None, "MP4 URL not found in props"

        return {
            "mp4": mp4_url,
            "filename": filename
        }, None

    except Exception as e:
        return None, str(e)


@app.route('/resolve')
def resolve():
    embed_url = request.args.get('url')

    if not embed_url:
        return jsonify({"error": "Missing 'url' parameter"}), 400

    # Validasi harus dari filedon.co
    if 'filedon.co/embed/' not in embed_url:
        return jsonify({"error": "Only filedon.co embed URLs are supported"}), 400

    result, error = get_filedon_mp4(embed_url)

    if error:
        return jsonify({"error": error}), 500

    return jsonify({
        "status": "success",
        "mp4": result['mp4'],
        "filename": result['filename']
    })


@app.route('/')
def index():
    return jsonify({"status": "Filedon Resolver is running"})


if __name__ == '__main__':
    app.run(debug=True)
