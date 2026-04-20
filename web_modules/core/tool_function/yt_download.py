from pathlib import Path
import yt_dlp
import json

with open('debug_final_results.json', 'r', encoding='utf-8') as f:
    data = json.load(f)





def download_audio(id: str):
    
    output_dir = Path(r"C:\Users\kniou\Documents\project_in_1141\guitar_mp3")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / id
    url = f"https://www.youtube.com/watch?v={id}"

    ydl_opts = {
        'format': 'bestaudio[ext=m4a]/bestaudio/best',
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Linux; Android 10; SM-G975F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Mobile Safari/537.36'
        },
        'extractor_args': {
            'youtube': {'player_client': ['android', 'web']}
        },
        'noplaylist': True,
        'outtmpl': str(output_path),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'wav',
            'preferredquality': '192',
        }],
        # 🔹在這裡指定 ffmpeg 參數，強制單聲道 16 kHz
        'postprocessor_args': [
            '-ar', '16000',  # 取樣率
            '-ac', '1'       # 聲道數
        ],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        wav_file = Path(str(output_path) + '.wav').resolve()
        return str(wav_file)

    except Exception as e:
        print("下載失敗：", e)
        return None
    

songid = []

for item in data: 
    video_id = item["video_info"]["video_id"]
    download_audio(video_id )
    songid.append(video_id)

print(songid)