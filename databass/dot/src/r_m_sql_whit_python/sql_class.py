import json
from sqlalchemy import text
from typing import Optional, Dict, List

class Sql:

    @staticmethod
    async def get_artist_name(db, source: str):
        """撈出尚未處理原始資料的藝人"""
        sql = text("""
            SELECT TOP 10 a.id, a.name
            FROM seed_artist a
            WHERE NOT EXISTS (
                SELECT 1
                FROM raw_data r
                WHERE r.entity_id = a.id
                AND r.entity_type = 'artist'
                AND r.source = :source
            )
        """)
        result = await db.execute(sql, {"source": source})
        return result.fetchall()

    @staticmethod
    async def insert_raw(db, e_id: int, e_type: str, source: str, ext_id: str, url: str, data: dict):
        """通用原始資料寫入方法"""
        # 1. 檢查是否已經存在
        check_sql = text("""
            SELECT 1 FROM raw_data 
            WHERE entity_type = :e_type 
            AND entity_id = :e_id 
            AND source = :source
        """)
        exists = await db.execute(check_sql, {
            "e_type": e_type, 
            "e_id": e_id, 
            "source": source
        })

        if exists.scalar():
            return

        # 2. 插入資料
        insert_sql = text("""
            INSERT INTO raw_data (entity_type, entity_id, source, external_id, url, data_json)
            VALUES (:e_type, :e_id, :source, :ext_id, :url, :data_json)
        """)
        await db.execute(insert_sql, {
            "e_type": e_type,
            "e_id": e_id,
            "source": source,
            "ext_id": ext_id,
            "url": url,
            "data_json": json.dumps(data, ensure_ascii=False)
        })
    # 在 Sql 類別中加入或更名
    # 在 Sql 類別中加入或更名
    @staticmethod
    async def raw_data_exists(db, e_id: int, e_type: str, source: str) -> bool:
        """
        檢查 raw_data 是否已有此筆紀錄
        :param e_id: 實體 ID (seed_artist.id, seed_song.id 等)
        :param e_type: 'artist', 'album', 'song'
        :param source: 'MusicBrainz', 'Genius'
        """
        sql = text("""
            SELECT 1 FROM raw_data 
            WHERE entity_id = :e_id 
            AND entity_type = :e_type 
            AND source = :source
        """)
        res = await db.execute(sql, {
            "e_id": e_id, 
            "e_type": e_type, 
            "source": source
        })
        return res.scalar() is not None
    
    @staticmethod
    async def song_lyrics_exists(db, song_id: int) -> bool:
        """檢查特定歌曲是否已有 Genius 歌詞原始資料"""
        # 這裡配合你的 schema，將 entity_id 改為 entity_id，並移除不存在的 song_id 欄位
        sql = text("""
            SELECT 1
            FROM raw_data
            WHERE entity_id = :song_id
            AND entity_type = 'song'
            AND source = 'Genius'
        """)
        exists = await db.execute(sql, {"song_id": song_id})
        return exists.scalar() is not None
    
    @staticmethod
    async def get_processed_artists_mbid(db):
        """撈出已經有 MBID 的藝人供後續抓取歌曲用"""
        sql = text("""
            SELECT entity_id, external_id 
            FROM raw_data 
            WHERE entity_type = 'artist' AND source = 'MusicBrainz'
        """)
        result = await db.execute(sql)
        return result.fetchall()

    @staticmethod
    async def insert_seed_album(db, title: str) -> int:
        """插入專輯並回傳 ID，若同名則回傳既有 ID"""
        # 簡單檢查：同名就不重複插 (實務上可加 artist_id 判定更準)
        check = await db.execute(text("SELECT id FROM seed_album WHERE title = :t"), {"t": title})
        row = check.fetchone()
        if row: return row.id

        res = await db.execute(
            text("INSERT INTO seed_album (title) OUTPUT INSERTED.id VALUES (:t)"), 
            {"t": title}
        )
        return res.scalar()

    @staticmethod
    async def insert_seed_song(db, title: str) -> int:
        """插入歌曲並回傳 ID"""
        check = await db.execute(text("SELECT id FROM seed_song WHERE title = :t"), {"t": title})
        row = check.fetchone()
        if row: return row.id

        res = await db.execute(
            text("INSERT INTO seed_song (title) OUTPUT INSERTED.id VALUES (:t)"), 
            {"t": title}
        )
        return res.scalar()

    @staticmethod
    async def bind_artist_album_song(db, a_id, al_id, s_id, track_no=None):
        """建立所有關聯表紀錄"""
        # 綁定 Artist - Album
        await db.execute(text("""
            IF NOT EXISTS (SELECT 1 FROM seed_artist_album WHERE artist_id=:a AND album_id=:al)
            INSERT INTO seed_artist_album (artist_id, album_id) VALUES (:a, :al)
        """), {"a": a_id, "al": al_id})

        # 綁定 Artist - Song
        await db.execute(text("""
            IF NOT EXISTS (SELECT 1 FROM seed_artist_song WHERE artist_id=:a AND song_id=:s)
            INSERT INTO seed_artist_song (artist_id, song_id) VALUES (:a, :s)
        """), {"a": a_id, "s": s_id})

        # 綁定 Album - Song
        await db.execute(text("""
            IF NOT EXISTS (SELECT 1 FROM seed_album_song WHERE album_id=:al AND song_id=:s)
            INSERT INTO seed_album_song (album_id, song_id, track_no) VALUES (:al, :s, :tn)
        """), {"al": al_id, "s": s_id, "tn": track_no})

        @staticmethod
        async def song_find_artist(db):
            """撈出所有歌曲及其主要藝人，用來餵給 Genius"""
            sql = text("""
                SELECT s.id AS sid, s.title AS sname, a.name AS arname
                FROM seed_song s
                JOIN seed_artist_song sas ON s.id = sas.song_id
                JOIN seed_artist a ON sas.artist_id = a.id
                WHERE sas.role_name = 'primary'
            """)
            result = await db.execute(sql)
            return result.fetchall()

     

    @staticmethod
    async def get_songs_needing_lyrics(db):
        """過濾掉已成功與失敗超過 3 次的歌曲"""
        sql = text("""
            SELECT TOP 20 s.id AS sid, s.title AS sname, a.name AS arname
            FROM seed_song s
            JOIN seed_artist_song sas ON s.id = sas.song_id
            JOIN seed_artist a ON sas.artist_id = a.id
            WHERE 
                -- 1. 沒在 raw_data (成功區)
                NOT EXISTS (
                    SELECT 1 FROM raw_data r 
                    WHERE r.entity_id = s.id AND r.entity_type = 'song' AND r.source = 'Genius'
                )
                -- 2. 沒在 task_status 且次數 >= 3 (黑名單區)
                AND NOT EXISTS (
                    SELECT 1 FROM task_status t
                    WHERE t.entity_id = s.id AND t.entity_type = 'song' AND t.source = 'Genius' AND t.count >= 3
                )
        """)
        result = await db.execute(sql)
        return result.fetchall()
    
    @staticmethod
    async def mark_task_failed(db, e_id, e_type, source):
        """標記失敗，若已存在則 count + 1"""
        sql = text("""
            MERGE INTO task_status AS target
            USING (SELECT :id AS e_id, :type AS e_type, :src AS source) AS source
            ON (target.entity_id = source.e_id 
                AND target.entity_type = source.e_type 
                AND target.source = source.source)
            WHEN MATCHED THEN
                UPDATE SET count = target.count + 1, since = SYSDATETIME()
            WHEN NOT MATCHED THEN
                INSERT (entity_id, entity_type, source, count, status)
                VALUES (:id, :type, :src, 1, 'failed');
        """)
        await db.execute(sql, {"id": e_id, "type": e_type, "src": source})