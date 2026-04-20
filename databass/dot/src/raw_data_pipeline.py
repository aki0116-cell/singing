import asyncio
import aiohttp
from dot.src.raw_services.musicbrainz import MusicBrainzService
from dot.src.raw_services.genius import GeniusService
from dot.src.r_m_sql_whit_python.sql_class import Sql

# --- Worker A: 藝人基礎資料 ---
async def artist_worker(db_manager):
    source_name = "MusicBrainz"
    mb_service = MusicBrainzService()
    print("[Worker A] 啟動：藝人資料抓取")
    
    while True:
        try:
            async with db_manager.get_session() as db:
                artists = await Sql.get_artist_name(db, source=source_name)
                
                if not artists:
                    print("[Worker A] 暫無新藝人，休息 30 秒...")
                    await asyncio.sleep(30)
                    continue

                async with aiohttp.ClientSession() as session:
                    for row in artists:
                        print(f"[Worker A] 搜尋藝人: {row.name}")
                        artist_json = await mb_service.search_artist(session, row.name)
                        
                        if artist_json:
                            mbid = artist_json["id"]
                            await Sql.insert_raw(
                                db=db, e_id=row.id, e_type="artist", 
                                source=source_name, ext_id=mbid, 
                                url=f"https://musicbrainz.org/artist/{mbid}", data=artist_json
                            )
                            await db.commit()
                            print(f"已存入 {row.name}")
                        else:
                            # 建議這裡也加入 task_status 紀錄，避免一直搜不存在的藝人
                            await Sql.mark_task_failed(db, row.id, "artist", source_name)
                            await db.commit()
        except Exception as e:
            print(f"[Worker A Error] {e}")
        
        await asyncio.sleep(5)

# --- Worker B: 專輯與歌曲 ---
async def album_song_worker(db_manager):
    source_name = "MusicBrainz"
    mb_service = MusicBrainzService()
    print("[Worker B] 啟動：專輯與歌曲抓取")
    
    while True:
        try:
            async with db_manager.get_session() as db:
                # 1. 取得有 MBID 但還沒抓過專輯的藝人
                artists = await Sql.get_processed_artists_mbid(db) 
                
                if not artists:
                    print("[Worker B] 暫無待處理藝人，休息 30 秒...")
                    await asyncio.sleep(30)
                    continue

                async with aiohttp.ClientSession() as session:
                    for art in artists:
                        a_id, mbid = art.entity_id, art.external_id
                        releases = await mb_service.get_releases_with_tracks(session, mbid)
                        
                        if not releases:
                            await Sql.mark_task_failed(db, a_id, "artist_album", source_name)
                            await db.commit()
                            continue
                        
                        for rel in releases:
                            al_id = await Sql.insert_seed_album(db, rel.get("title"))
                            await Sql.insert_raw(db, al_id, "album", source_name, rel["id"], 
                                               f"https://musicbrainz.org/release/{rel['id']}", rel)

                            for disc in rel.get("media", []):
                                for track in disc.get("tracks", []):
                                    song_title = track.get("recording", {}).get("title")
                                    if not song_title: continue
                                    
                                    s_id = await Sql.insert_seed_song(db, song_title)
                                    await Sql.insert_raw(db, s_id, "song", source_name, track["recording"]["id"],
                                                       f"https://musicbrainz.org/recording/{track['recording']['id']}", track)
                                    await Sql.bind_artist_album_song(db, a_id, al_id, s_id, track.get("position"))
                            
                            await db.commit()
                        print(f"藝人 ID:{a_id} 專輯處理完成")
        except Exception as e:
            print(f"[Worker B Error] {e}")
            
        await asyncio.sleep(5)

# --- Worker C: 歌詞 ---
async def lyrics_worker(db_manager, genius_token):
    source_name = "Genius"
    genius_service = GeniusService(genius_token)
    print("[Worker C] 啟動：歌詞抓取")
    
    while True:
        try:
            async with db_manager.get_session() as db:
                # 使用優化後的 SQL：過濾掉已成功或失敗 > 3 次的歌曲
                songs = await Sql.get_songs_needing_lyrics(db)
                
                if not songs:
                    print("[Worker C] 暫無待補歌詞，休息 60 秒...")
                    await asyncio.sleep(60)
                    continue

                for song in songs:
                    sid, sname, arname = song.sid, song.sname, song.arname
                    
                    # 使用通用的檢查邏輯 (外面傳參數)
                    if await Sql.raw_data_exists(db, sid, "song", source_name):
                        continue

                    lyrics_res = await genius_service.get_lyrics_async(sname, arname)
                    
                    if lyrics_res:
                        await Sql.insert_raw(
                            db=db, e_id=sid, e_type="song", source=source_name,
                            ext_id=lyrics_res["url"], url=lyrics_res["url"], data=lyrics_res
                        )
                        print(f"成功補齊: {sname}")
                    else:
                        # 查無資料，記入 task_status (count + 1)
                        await Sql.mark_task_failed(db, sid, "song", source_name)
                        print(f"查無歌詞: {sname}")
                    
                    await db.commit()
                    await asyncio.sleep(3) # Genius 稍微慢一點比較安全
        except Exception as e:
            print(f"[Worker C Error] {e}")

        await asyncio.sleep(5)