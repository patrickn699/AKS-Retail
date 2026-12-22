IF OBJECT_ID('dbo.AppUsers', 'U') IS NULL
BEGIN
 CREATE TABLE dbo.AppUsers (
  id INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
  name NVARCHAR(150) NOT NULL,
  email NVARCHAR(255) NOT NULL UNIQUE,
  password_hash NVARCHAR(255) NOT NULL,
  created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
 );
END;
GO
IF OBJECT_ID('dbo.AppSessions', 'U') IS NULL
BEGIN
 CREATE TABLE dbo.AppSessions (
  token_hash CHAR(64) NOT NULL PRIMARY KEY,
  user_id INT NOT NULL REFERENCES dbo.AppUsers(id) ON DELETE CASCADE,
  csrf_hash CHAR(64) NOT NULL,
  created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
  expires_at DATETIME2 NOT NULL
 );
 CREATE INDEX IX_AppSessions_user_id ON dbo.AppSessions(user_id);
 CREATE INDEX IX_AppSessions_expires_at ON dbo.AppSessions(expires_at);
END;
GO
