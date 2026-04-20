USE master;
GO

DROP DATABASE IF EXISTS row_db;
GO

CREATE DATABASE raw_db;
GO

USE raw_db;
GO


-- =========================================
-- 1. 主表：只放最小必要資料
-- =========================================

CREATE TABLE seed_artist (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL
);

CREATE TABLE seed_album (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(255) NOT NULL
);

CREATE TABLE seed_song (
    id INT IDENTITY(1,1) PRIMARY KEY,
    title NVARCHAR(255) NOT NULL
);


-- =========================================
-- 2. 多對多關聯表
-- =========================================

CREATE TABLE seed_artist_song (
    artist_id INT NOT NULL,
    song_id INT NOT NULL,
    role_name NVARCHAR(50) NOT NULL DEFAULT 'primary',
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT PK_seed_artist_song
        PRIMARY KEY (artist_id, song_id, role_name),

    CONSTRAINT FK_seed_artist_song_artist
        FOREIGN KEY (artist_id) REFERENCES seed_artist(id)
        ON DELETE CASCADE,

    CONSTRAINT FK_seed_artist_song_song
        FOREIGN KEY (song_id) REFERENCES seed_song(id)
        ON DELETE CASCADE
);

CREATE TABLE seed_artist_album (
    artist_id INT NOT NULL,
    album_id INT NOT NULL,
    role_name NVARCHAR(50) NOT NULL DEFAULT 'primary',
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT PK_seed_artist_album
        PRIMARY KEY (artist_id, album_id, role_name),

    CONSTRAINT FK_seed_artist_album_artist
        FOREIGN KEY (artist_id) REFERENCES seed_artist(id)
        ON DELETE CASCADE,

    CONSTRAINT FK_seed_artist_album_album
        FOREIGN KEY (album_id) REFERENCES seed_album(id)
        ON DELETE CASCADE
);

CREATE TABLE seed_album_song (
    album_id INT NOT NULL,
    song_id INT NOT NULL,
    track_no INT NULL,
    disc_no INT NULL,
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT PK_seed_album_song
        PRIMARY KEY (album_id, song_id),

    CONSTRAINT FK_seed_album_song_album
        FOREIGN KEY (album_id) REFERENCES seed_album(id)
        ON DELETE CASCADE,

    CONSTRAINT FK_seed_album_song_song
        FOREIGN KEY (song_id) REFERENCES seed_song(id)
        ON DELETE CASCADE
);


-- =========================================
-- 3. 原始資料表：存外部來源 JSON
-- =========================================

CREATE TABLE raw_data (
    id INT IDENTITY(1,1) PRIMARY KEY,

    entity_type NVARCHAR(20) NOT NULL
        CHECK (entity_type IN ('artist', 'album', 'song')),

    entity_id INT NOT NULL,

    source NVARCHAR(100) NOT NULL,
    external_id NVARCHAR(255) NULL,
    url NVARCHAR(500) NULL,
    data_json NVARCHAR(MAX) NULL,

    since DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);


-- =========================================
-- 4. 建議加的索引
-- =========================================

CREATE INDEX idx_seed_artist_name ON seed_artist(name);
CREATE INDEX idx_seed_album_title ON seed_album(title);
CREATE INDEX idx_seed_song_title ON seed_song(title);

CREATE INDEX idx_raw_data_lookup
ON raw_data(entity_type, entity_id, source);
GO