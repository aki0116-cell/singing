import os
from dotenv import load_dotenv
import requests
from typing import List
from urllib.parse import urlparse, parse_qs

import requests
from requests.adapters import HTTPAdapter, Retry


session = requests.Session()
retries = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[500, 502, 503, 504]
)
session.mount("https://", HTTPAdapter(max_retries=retries))

load_dotenv()
key = os.getenv("YOUTUBE_API_KEY")  
class YoutubeService:
    @staticmethod
    def get_video_data(url):
        print("get_video_data")
        video_id_list = extract_youtube_video_ids(url)
        video_ids_string = ",".join(video_id_list)

        video_api = (
            "https://www.googleapis.com/youtube/v3/videos?"
            "part=snippet,statistics"
            f"&id={video_ids_string}"
            f"&key={key}"
        )

        try:
            response = session.get(video_api, timeout=5)
            response.raise_for_status()
        except Exception as e:
            print(" YouTube API 錯誤：", e)
            return []

        data = response.json()
        result = []

        for i in data.get("items", []):
            result.append({
                "video_id": i["id"],
                "video_title": i["snippet"]["title"],
                "video_channel": i["snippet"]["channelTitle"],
                "view_count": i["statistics"].get("viewCount", "N/A"),
                "tags": i["snippet"].get("tags", [])
            })

        return result



def extract_youtube_video_ids(url):
    print("extract_youtube_video_id")
    parsed = urlparse(url)
    query = parse_qs(parsed.query)

    # playlist
    if "list" in query:
        playlist_id = query["list"][0]

        playlist_api = (
            "https://www.googleapis.com/youtube/v3/playlistItems?"
            "part=snippet"
            f"&playlistId={playlist_id}"
            "&maxResults=40"
            f"&key={key}"
        )

        try:
            res = session.get(playlist_api, timeout=5)
            res.raise_for_status()
        except Exception as e:
            print(" Playlist API 錯誤：", e)
            return []

        data = res.json()

        video_ids = []
        for i in data.get("items", []):
            snippet = i.get("snippet", {})
            resource = snippet.get("resourceId", {})

            vid = resource.get("videoId")
            if vid:
                video_ids.append(vid)

        print(f"{len(video_ids)} 部影片（已處理 Mix playlist）")
        return video_ids


