import requests
import os
import json
from typing import Optional, Dict, Any
from dotenv import load_dotenv
import re
import lyricsgenius
import concurrent.futures
import time
from pathlib import Path
from typing import Optional, Dict, List, Any


genius_api_key = os.getenv("Genius_API_KEY")
genius = lyricsgenius.Genius(genius_api_key, timeout=15, retries=3)
url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")
url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"


def get_access_token(client_id: str, client_secret: str) -> Optional[str]:
    print("get_access_token")
    auth_url = "https://accounts.spotify.com/api/token"
    
    try:
        auth_response = requests.post(auth_url, {
            'grant_type': 'client_credentials',
            'client_id': client_id,
            'client_secret': client_secret,
        })
        auth_response.raise_for_status()

        auth_data = auth_response.json()
        return auth_data.get('access_token')

    except requests.exceptions.RequestException as e:
        print(f"Error getting Spotify token: {e}")
        return None
    
import requests # 假設 requests 庫已導入

def search_song_data(title: str, artist: str, access_token: str) -> Optional[Dict[str, Any]]:
    print("search_song_data")
    search_url = "https://api.spotify.com/v1/search"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    query = f'track:{title} artist:{artist}'
    params = {"q": query, "type": "track", "limit": 1}
    r = requests.get(search_url, headers=headers, params=params)
    r.raise_for_status()
    data = r.json()
    items = data.get("tracks", {}).get("items", [])
    if not items:
        return None

    track = items[0]
    album = track.get("album", {})

    artists = track.get("artists", [])
    artist_id = None
    if artists and artists[0].get("id"):
        artist_id = artists[0]["id"]

    return {
        "track": track,
        "album": album,
        "artist_id": artist_id
    }



def fetch_artist_details(artist_id, access_token):
    url = f"https://api.spotify.com/v1/artists/{artist_id}"
    headers = {"Authorization": f"Bearer {access_token}"}

    r = requests.get(url, headers=headers)
    r.raise_for_status()
    return r.json()


def get_lyrics(title: str, artist: str, max_retries=3):
    artist_clean = re.sub(r" - Topic$", "", artist).strip()

    for i in range(1, max_retries + 1):
        try:
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(genius.search_song, title, artist_clean)
                song = future.result(timeout=20)

            if not song:
                print("找不到歌詞")
                return None

            return {
                "lyrics": song.lyrics,
                "url": song.url
            }

        except Exception as e:
            print(e)
            time.sleep(3)

    return None


def extract_json_from_text(text: str):
    try:
        start = text.find('{')
        end = text.rfind('}')

        if start == -1 or end == -1:
            return None

        json_string = text[start:end + 1].strip() #+1是為了{ ... } 整包抓下來
        return json.loads(json_string)

    except Exception as e:
        print(e)
        return None




class SearchSongData:
    
    @staticmethod

    def get_clean_spotify_info(title: str, artist: str) -> Optional[Dict[str, Any]]:
        print("get_clean_spotify_info")
        
        access_token = get_access_token(client_id, client_secret)

        base = search_song_data(title, artist, access_token)
        if not base:
            return None

        artist_details = []
        aid = base.get("artist_id") 
        
        if aid: 
            print("in Aid")
            
            # === 關鍵修改點：移除迴圈，只處理一個 ID ===
            detail = fetch_artist_details(aid, access_token)
            artist_details.append({
                "name": detail.get("name"),
                "id": detail.get("id"),
                "genres": detail.get("genres", []),
                "image": detail.get("images", [{}])[0].get("url")
            })
        else:
            print("未找到歌手ID，跳過 fetch_artist_details 步驟。")

        lyrics = get_lyrics(title, artist)

        clean = {
            "track": {
                "name": base["track"].get("name"),
                "id": base["track"].get("id"),
                "release_year": base["album"].get("release_date", "")[:4],
                "image": base["album"].get("images", [{}])[0].get("url"),
                "lyrics": lyrics
            },
            "album": {
                "name": base["album"].get("name"),
                "id": base["album"].get("id"),
                "release_date": base["album"].get("release_date"),
                "image": base["album"].get("images", [{}])[0].get("url"),
            },
            "artists": artist_details 
        }

        return clean


    @staticmethod

    def check_titles_and_artists_batch(video_list: List[Dict[str, str]]) -> List[Dict[str, str]]:
        print("check_titles_and_artists_batch")
        
        if not gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")

        list_for_ai = []
        for i, item in enumerate(video_list):
            channel = item.get("video_channel")
            title = item.get("video_title")
            line = f"{i+1}. 頻道:{channel}, 標題:{title}"
            list_for_ai.append(line)

        list_for_ai = "\n".join(list_for_ai)

        prompt_text = f"""
        請嚴格依照以下步驟執行，並**只**以 JSON 陣列格式回覆：

        **輸入資料列表 (共 {len(video_list)} 項)：**
        ---
        {list_for_ai}
        ---

    **處理要求：**
    針對列表中的每一項，請以各大主流音樂平台（Spotify、Apple Music 等）的**正式官方發行資訊**為唯一基準，判定最正確的歌手原文名稱與官方曲名。

    **請嚴格忽略並刪除所有非正式資訊或修飾詞，包含但不限於：**
    1. 任何形式的**版本註記**：例如 (Live)、(Acoustic Ver.)、(Cover)、(Remix)、(TV Size)、(Concert Ver.) 等。
    2. 任何**非官方場合描述**：例如 紅白歌合戰、演唱會、電影版主題曲、官方中譯等。
    3. YouTube 來源若來自「Topic」頻道或羅馬拼音，請**一律以音樂平台的原文名稱為主**。

    1. **歌手 (Artist)：**
    請提供主要演唱者在音樂平台上顯示的**原文名稱**。

    2. **歌名 (Title)：**
    請提供該曲目在音樂平台上顯示的**最乾淨原文正式歌名**，
    **不得包含任何**歌手名、專輯名、創作者、翻譯、括號內容或其他描述文字。

    **輸出格式限制：**
    請只用一個單一的 JSON 陣列回覆，陣列中的每個元素必須包含以下兩個鍵：
    1. "artist": [歌手的原文名稱]
    2. "title": [最乾淨的原文歌名]

    **範例輸出格式：**
    [
        {{"artist": "[第一項歌手]", "title": "[第一項歌名]"}},
        {{"artist": "[第二項歌手]", "title": "[第二項歌名]"}},
        // ... 其他項目
    ]
    """

        headers = {"Content-Type": "application/json"}
        
        data = {
            "model": "gemini-2.5-flash",
            "contents": [{"parts": [{"text": prompt_text}]}],
            "generationConfig": {
                "temperature": 0.2
            },
            "tools": [{"googleSearch": {}}]
        }

        try:
            
            response = requests.post(f"{url}?key={gemini_api_key}", headers=headers, json=data)

            if response.status_code == 200:
                response_json = response.json()
                if response_json.get("candidates"):
                    ai_response_text = response_json["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"AI 回覆內容: {ai_response_text[:100]}...") # 只打印前100個字元
                    
                    # 嘗試提取和解析 JSON 陣列
                    # 我們需要調整 extract_json_from_text 以處理陣列
                    try:
                        # 尋找 JSON 陣列的起點和終點
                        start = ai_response_text.find('[')
                        end = ai_response_text.rfind(']')
                        if start != -1 and end != -1:
                            json_string = ai_response_text[start:end+1].strip()
                            return json.loads(json_string) # 預期返回一個 List[Dict]
                        return [{"artist": "API_PARSE_ERROR", "title": "API_PARSE_ERROR"}] * len(video_list)
                    except json.JSONDecodeError:
                        return [{"artist": "API_PARSE_ERROR", "title": "API_PARSE_ERROR"}] * len(video_list)
            
            # 處理 API 錯誤
            print(f"--- 偵錯資訊：API 失敗 ---")
            print(f"HTTP 狀態碼: {response.status_code}")
            print(f"API 錯誤詳情: {response.text}")
            print(f"--------------------------")
            return [{"artist": "API_FAILED", "title": "API_FAILED"}] * len(video_list)
                
        except requests.exceptions.RequestException:
            # 處理連線錯誤
            return [{"artist": "CONNECTION_ERROR", "title": "CONNECTION_ERROR"}] * len(video_list)
    


