import asyncio
import signal
import sys
from dotenv import load_dotenv
from databass.manager import DatabaseManager
import os




# 請確保路徑與你的專案結構一致
from dot.src.raw_data_pipeline import (
    artist_worker, 
    album_song_worker, 
    lyrics_worker
)
load_dotenv()
# 建議將敏感資訊放在環境變數或 config
GENIUS_TOKEN = "AIzaSyAdYZ5uMQwc3w0eg9QS9GlBXlHvxRkrOfQ"
DB_CONFIG_PATH = r"dot\row_connect\db_config\r_sq_config.json"

async def main():
    # 1. 初始化資料庫管理員
    raw_db_manager = DatabaseManager(DB_CONFIG_PATH)
    
    print("="*50)
    print("Music Data Synchronization System 啟動中...")
    print(f"啟動時間: {asyncio.get_event_loop().time()}")
    print("="*50)

    # 2. 建立任務清單
    # 我們將所有 Worker 放入任務中併發執行
    tasks = [
        asyncio.create_task(artist_worker(raw_db_manager), name="Artist-Worker"),
        asyncio.create_task(album_song_worker(raw_db_manager), name="Album-Song-Worker"),
        asyncio.create_task(lyrics_worker(raw_db_manager, GENIUS_TOKEN), name="Lyrics-Worker")
    ]

    # 3. 處理關閉訊號 (Ctrl+C)
    def handle_exit():
        print("\n\n正在接收停止指令，正在安全關閉 Worker...")
        for task in tasks:
            task.cancel()

    # 在 Windows 或 Linux 下監聽終端關閉
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, handle_exit)
        except NotImplementedError:
            # Windows 不支援 add_signal_handler 的處理方式
            pass

    # 4. 併發執行並等待
    try:
        await asyncio.gather(*tasks, return_exceptions=True)
    except asyncio.CancelledError:
        print("所有 Worker 已停止。")
    except Exception as e:
        print(f"系統發生非預期錯誤: {e}")
    finally:
        print("="*50)
        print("系統已完全關閉。")
        print("="*50)

if __name__ == "__main__":
    try:
        # 使用 asyncio.run 啟動
        asyncio.run(main())
    except KeyboardInterrupt:
        # 捕捉 Windows 下的 Ctrl+C
        pass