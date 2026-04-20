import yt_dlp
import os

# 建議先建立資料夾，避免報錯
output_dir = 'downloads'
if not os.path.exists(output_dir):
    os.makedirs(output_dir)


def download_as_mp3(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        # 這裡設定路徑： downloads/%(title)s.mp3
        'outtmpl': f'{output_dir}/%(title)s.%(ext)s', 
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])



download_as_mp3("https://www.youtube.com/shorts/BL8pxYYYmSw")