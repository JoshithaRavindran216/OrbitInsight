-- Step 1: Select the database
USE SatelliteDB;

-- Step 2: Create the table if it doesn't already exist
CREATE TABLE IF NOT EXISTS Satellite (
    satellite_id INT PRIMARY KEY,
    satellite_name VARCHAR(50),
    agency VARCHAR(50),
    status VARCHAR(20)
);

-- Step 3: Check the table structure
DESCRIBE Satellite;

-- Step 4: Insert the first satellite record
INSERT INTO Satellite
    (satellite_id, satellite_name, agency, status)
VALUES
    (1, 'Cartosat-2', 'ISRO', 'Operational');

-- Step 5: Display all satellite records
SELECT * FROM Satellite;
USE SatelliteDB;

INSERT INTO Satellite
    (satellite_id, satellite_name, agency, status)
VALUES
    (2, 'RISAT-1', 'ISRO', 'Operational'),
    (3, 'INSAT-3D', 'ISRO', 'Operational');

SELECT * FROM Satellite;

SELECT COUNT(*) AS total_satellites
FROM Satellite;

USE SatelliteDB;

UPDATE Satellite
SET status = 'Under Maintenance'
WHERE satellite_id = 3;

SELECT * FROM Satellite;

USE SatelliteDB;

DELETE FROM Satellite
WHERE satellite_id = 2;

SELECT * FROM Satellite;


USE SatelliteDB;

SELECT *
FROM Satellite
WHERE agency = 'ISRO';


SELECT satellite_name, status
FROM Satellite
WHERE status = 'Operational';


USE SatelliteDB;

SELECT *
FROM Satellite
ORDER BY satellite_name ASC;


SELECT *
FROM Satellite
ORDER BY satellite_name DESC;


USE SatelliteDB;

SELECT *
FROM Satellite
WHERE satellite_name LIKE 'C%';

USE SatelliteDB;

-- Count the total satellites
SELECT COUNT(*) AS total_satellites
FROM Satellite;

-- Count satellites for each agency
SELECT agency, COUNT(*) AS satellite_count
FROM Satellite
GROUP BY agency;

-- Find the highest satellite ID
SELECT MAX(satellite_id) AS highest_satellite_id
FROM Satellite;


USE SatelliteDB;

CREATE TABLE IF NOT EXISTS Mission (
    mission_id INT PRIMARY KEY,
    mission_name VARCHAR(100),
    satellite_id INT,
    launch_year INT,
    FOREIGN KEY (satellite_id)
        REFERENCES Satellite(satellite_id)
);

INSERT IGNORE INTO Mission
    (mission_id, mission_name, satellite_id, launch_year)
VALUES
    (101, 'Earth Observation', 1, 2007),
    (102, 'Weather Monitoring', 3, 2013);

SELECT * FROM Mission;


SELECT
    Satellite.satellite_name,
    Mission.mission_name,
    Mission.launch_year
FROM Satellite
INNER JOIN Mission
    ON Satellite.satellite_id = Mission.satellite_id;