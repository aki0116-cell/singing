create DATABASE  music_db;

use music_db;

CREATE TABLE artist (
    aid INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL,
    type BIT NOT NULL DEFAULT 0, -- 0 個人 1 團體
    other_name NVARCHAR(255) NULL,
    nation NVARCHAR(255) NULL,
    since_release DATE NULL,
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    last_update DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE song (
    sid INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL,
    since_release DATE NULL,
    other_name NVARCHAR(255) NULL,
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    last_update DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE album (
    alid INT IDENTITY(1,1) PRIMARY KEY,
    name NVARCHAR(255) NOT NULL, 
	type TINYINT NOT NULL DEFAULT 0 ,-- 0=EP, 1=LP, 2=Single, 3=Compilation, 4=Other
    since_release DATE NULL,
    other_name NVARCHAR(255) NULL,
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    last_update DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);

CREATE TABLE lyric (
    lid INT IDENTITY(1,1) PRIMARY KEY,
    song_id INT NOT NULL,
    content NVARCHAR(MAX) NULL,
    language NVARCHAR(50) NULL,
    type TINYINT NOT NULL DEFAULT 0, -- 0 原文 1 翻譯 2 羅馬
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    last_update DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT FK_lyric_song
        FOREIGN KEY (song_id) REFERENCES song(sid)
        ON DELETE CASCADE
);

CREATE TABLE atoal (
    aid INT NOT NULL,
    alid INT NOT NULL,
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    last_update DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
	role_name NVARCHAR(50) NOT NULL DEFAULT 'primary',

    CONSTRAINT PK_atoal PRIMARY KEY (aid, alid, role_name),

    CONSTRAINT FK_atoal_artist
        FOREIGN KEY (aid) REFERENCES artist(aid)
        ON DELETE CASCADE,

    CONSTRAINT FK_atoal_album
        FOREIGN KEY (alid) REFERENCES album(alid)
        ON DELETE CASCADE
);

CREATE TABLE atos (
    aid INT NOT NULL,
    sid INT NOT NULL,
    role_name NVARCHAR(50) NOT NULL DEFAULT 'primary',
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    last_update DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT PK_atos PRIMARY KEY (aid, sid, role_name),

    CONSTRAINT FK_atos_artist
        FOREIGN KEY (aid) REFERENCES artist(aid)
        ON DELETE CASCADE,

    CONSTRAINT FK_atos_song
        FOREIGN KEY (sid) REFERENCES song(sid)
        ON DELETE CASCADE
);

CREATE TABLE altos (
    alid INT NOT NULL,
    sid INT NOT NULL,
    since DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    last_update DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT PK_altos PRIMARY KEY (alid, sid),

    CONSTRAINT FK_altos_album
        FOREIGN KEY (alid) REFERENCES album(alid)
        ON DELETE CASCADE,

    CONSTRAINT FK_altos_song
        FOREIGN KEY (sid) REFERENCES song(sid)
        ON DELETE CASCADE
);