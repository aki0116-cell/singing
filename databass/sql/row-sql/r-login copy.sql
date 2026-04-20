-- =========================================
-- 1. 建立 Login（Server 層）
-- =========================================

CREATE LOGIN [113352014-rawdb-r]
WITH PASSWORD = '113352014-rawdb';

CREATE LOGIN [113352014-rawdb-w]
WITH PASSWORD = '113352014-rawdb';
GO


-- =========================================
-- 2. 切到你的 DB
-- =========================================

USE row_db;
GO


-- =========================================
-- 3. 建立 User（DB 層）
-- =========================================

-- read only
CREATE USER [113352014-rawdb-r]
FOR LOGIN [113352014-rawdb-r];

-- write + read
CREATE USER [113352014-rawdb-w]
FOR LOGIN [113352014-rawdb-w];
GO


-- =========================================
-- 4. 權限分配
-- =========================================

-- read user
ALTER ROLE db_datareader
ADD MEMBER [113352014-rawdb-r];

-- write user（含 select）
ALTER ROLE db_datawriter
ADD MEMBER [113352014-rawdb-w];

ALTER ROLE db_datareader
ADD MEMBER [113352014-rawdb-w];
GO