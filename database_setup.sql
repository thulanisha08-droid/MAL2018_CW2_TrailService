-- 1. Create Schema
CREATE SCHEMA CW2;
GO

-- 2. Create Tables
-- Table: APP_USER (To store owners)
CREATE TABLE CW2.APP_USER (
    OwnerID INT IDENTITY(1,1) PRIMARY KEY,
    OwnerName VARCHAR(100) NOT NULL,
    OwnerEmail VARCHAR(100) NOT NULL UNIQUE,
    Role VARCHAR(20) DEFAULT 'User'
);

-- Table: TRAIL (Main trail info)
CREATE TABLE CW2.TRAIL (
    TrailID INT IDENTITY(1,1) PRIMARY KEY,
    OwnerID INT NOT NULL,
    TrailName VARCHAR(100) NOT NULL,
    Difficulty VARCHAR(20),
    Distance DECIMAL(5,2),
    ElevationGain INT,
    EstTime VARCHAR(20),
    RouteType VARCHAR(50),
    Description VARCHAR(MAX),
    CONSTRAINT FK_Trail_Owner FOREIGN KEY (OwnerID) REFERENCES CW2.APP_USER(OwnerID) ON DELETE CASCADE
);

-- Table: WAYPOINT (For coordinates)
CREATE TABLE CW2.WAYPOINT (
    TrailID INT NOT NULL,
    SequenceNum INT NOT NULL,
    Latitude DECIMAL(9,6) NOT NULL,
    Longitude DECIMAL(9,6) NOT NULL,
    CONSTRAINT PK_Waypoint PRIMARY KEY (TrailID, SequenceNum),
    CONSTRAINT FK_Waypoint_Trail FOREIGN KEY (TrailID) REFERENCES CW2.TRAIL(TrailID) ON DELETE CASCADE
);

-- Table: TRAIL_LOG (For auditing)
CREATE TABLE CW2.TRAIL_LOG (
    LogID INT IDENTITY(1,1) PRIMARY KEY,
    TrailID INT,
    OwnerID INT,
    Action VARCHAR(20),
    LogTimestamp DATETIME DEFAULT GETDATE()
);
GO

-- 3. Create Trigger (Auto-log inserts)
CREATE OR ALTER TRIGGER CW2.trg_LogTrailInsert
ON CW2.TRAIL
AFTER INSERT
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO CW2.TRAIL_LOG (TrailID, OwnerID, Action, LogTimestamp)
    SELECT i.TrailID, i.OwnerID, 'INSERT', GETDATE()
    FROM inserted i;
END;
GO

-- 4. Create View (Easy viewing of trail + owner)
CREATE OR ALTER VIEW CW2.vw_TrailDetails
AS
SELECT t.TrailID, t.TrailName, u.OwnerName, t.Difficulty, t.Distance, t.Description
FROM CW2.TRAIL t
JOIN CW2.APP_USER u ON t.OwnerID = u.OwnerID;
GO

-- 5. Insert Demo Data
INSERT INTO CW2.APP_USER (OwnerName, OwnerEmail, Role)
VALUES 
('Ada Lovelace', 'grace@plymouth.ac.uk', 'Admin'),
('Tim Berners-Lee', 'tim@plymouth.ac.uk', 'User');

INSERT INTO CW2.TRAIL (OwnerID, TrailName, Difficulty, Distance, ElevationGain, EstTime, RouteType, Description)
VALUES 
(1, 'Plymbridge Circular', 'Moderate', 12.50, 350, '2h 30m', 'Loop', 'A scenic historical route.'),
(2, 'Dartmoor Trek', 'Hard', 25.00, 600, '5h 00m', 'Point-to-Point', 'Challenging route.');
GO

-- 6. Stored Procedures (CRUD for API)
-- Get All
CREATE OR ALTER PROCEDURE CW2.sp_GetTrails AS
BEGIN SELECT * FROM CW2.TRAIL; END;
GO

-- Get One
CREATE OR ALTER PROCEDURE CW2.sp_GetTrailByID @TrailID INT AS
BEGIN
    SELECT * FROM CW2.TRAIL WHERE TrailID = @TrailID;
    SELECT * FROM CW2.WAYPOINT WHERE TrailID = @TrailID ORDER BY SequenceNum;
END;
GO

-- Insert (Create)
CREATE OR ALTER PROCEDURE CW2.sp_InsertTrail
    @OwnerID INT, @TrailName VARCHAR(100), @Difficulty VARCHAR(20), 
    @Distance DECIMAL(5,2), @ElevationGain INT, @EstTime VARCHAR(20), 
    @RouteType VARCHAR(50), @Description VARCHAR(MAX)
AS
BEGIN
    INSERT INTO CW2.TRAIL (OwnerID, TrailName, Difficulty, Distance, ElevationGain, EstTime, RouteType, Description)
    VALUES (@OwnerID, @TrailName, @Difficulty, @Distance, @ElevationGain, @EstTime, @RouteType, @Description);
    SELECT SCOPE_IDENTITY() AS NewTrailID;
END;
GO

-- Update
CREATE OR ALTER PROCEDURE CW2.sp_UpdateTrail
    @TrailID INT, @TrailName VARCHAR(100), @Difficulty VARCHAR(20), 
    @Distance DECIMAL(5,2), @Description VARCHAR(MAX)
AS
BEGIN
    UPDATE CW2.TRAIL
    SET TrailName = @TrailName, Difficulty = @Difficulty, Distance = @Distance, Description = @Description
    WHERE TrailID = @TrailID;
END;
GO

-- Delete
CREATE OR ALTER PROCEDURE CW2.sp_DeleteTrail @TrailID INT AS
BEGIN
    DELETE FROM CW2.TRAIL WHERE TrailID = @TrailID;
END;
GO