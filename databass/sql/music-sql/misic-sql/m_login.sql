
CREATE LOGIN [113352014-musicdb-r]
WITH PASSWORD = '113352014-musicdb';

CREATE LOGIN [113352014-musicdb-w]
WITH PASSWORD = '113352014-musicdb';
GO


USE music_db;
GO


CREATE USER [113352014-musicdb-w]
FOR LOGIN [113352014-musicdb-w];
GO


ALTER ROLE db_datareader
ADD MEMBER [113352014-musicdb-r];


--writer + select權限

CREATE USER [113352014-musicdb-r]
FOR LOGIN [113352014-musicdb-r];

ALTER ROLE db_datawriter
ADD MEMBER [113352014-musicdb-w];



ALTER ROLE db_datareader
ADD MEMBER [113352014-musicdb-w];
GO