import os
import re
import asyncio
from typing import Optional, Dict
from lyricsgenius import Genius

class GeniusService:
    def __init__(self, api_key: str):
        self.genius = Genius(api_key, timeout=10, retries=2)
        self.genius.verbose = False 
        # 預編譯正則表達式，提升效率
        self.topic_re = re.compile(r"\s*-\s*Topic$", re.IGNORECASE)
        # 歌詞結尾常見的垃圾字串（Genius 特有）
        self.lyrics_suffix_re = re.compile(r"\d*Embed$", re.IGNORECASE)

    def _clean_artist_name(self, artist: str) -> str:
        """處理 YouTube 轉發藝人名稱常見的 - Topic 字樣"""
        if not artist:
            return ""
        return self.topic_re.sub("", artist).strip()

    def _clean_lyrics_content(self, lyrics: str) -> str:
        """清洗 Genius 抓回來的歌詞冗餘資訊"""
        if not lyrics:
            return ""
        # 移除結尾的 "123Embed" 字樣
        cleaned = self.lyrics_suffix_re.sub("", lyrics)
        # 移除第一行（通常是 Title Lyrics 這種標題）
        lines = cleaned.split('\n')
        if len(lines) > 1 and "Lyrics" in lines[0]:
            return '\n'.join(lines[1:]).strip()
        return cleaned.strip()

    async def get_lyrics_async(self, title: str, artist: str) -> Optional[Dict]:
        loop = asyncio.get_event_loop()
        
        # 1. 在搜尋前先做清洗
        clean_name = self._clean_artist_name(artist)
        
        try:
            print(f"[Genius] 正在搜尋: {title} - {clean_name}")
            song = await loop.run_in_executor(
                None, 
                lambda: self.genius.search_song(title, clean_name)
            )

            if not song:
                return None

            # 2. 抓到後對內容做二次清洗
            return {
                "lyrics": self._clean_lyrics_content(song.lyrics),
                "url": song.url,
                "genius_artist": song.artist # 順便存下 Genius 官方認定的歌手名
            }
        except Exception as e:
            print(f"[Genius Error] {title} - {clean_name}: {e}")
            return None