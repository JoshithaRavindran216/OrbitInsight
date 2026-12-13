
-- =====================================================
-- ADBMS PROJECT: SATELLITEDB
-- PHASE 1: BASIC SQL OPERATIONS
-- Purpose: Create and manage satellite records
-- =====================================================

-- Operation 1: Select the project database
CREATE DATABASE IF NOT EXISTS SatelliteDB;
USE SatelliteDB;


-- Operation 2: Create the Satellite table if it does not exist
CREATE TABLE IF NOT EXISTS Satellite (
    satellite_id INT PRIMARY KEY,
    satellite_name VARCHAR(50),
    agency VARCHAR(50),
    status VARCHAR(20)
);


-- Operation 3: Display the structure of the Satellite table
DESCRIBE Satellite;


-- Operation 4: Insert initial sample satellite records
-- INSERT IGNORE prevents duplicate primary-key errors on reruns
INSERT IGNORE INTO Satellite
    (satellite_id, satellite_name, agency, status)
VALUES
    (1, 'Cartosat-2', 'ISRO', 'Operational'),
    (2, 'RISAT-1', 'ISRO', 'Operational'),
    (3, 'INSAT-3D', 'ISRO', 'Operational');


-- Operation 5: Display all satellite records
SELECT * FROM Satellite;


-- Operation 6: Count the total number of satellite records
SELECT COUNT(*) AS total_satellites
FROM Satellite;


-- Operation 7: Update the status of satellite ID 3
UPDATE Satellite
SET status = 'Under Maintenance'
WHERE satellite_id = 3;


-- Operation 8: Display records to verify the update
SELECT * FROM Satellite;


-- Operation 9: Filter satellites belonging to ISRO
SELECT *
FROM Satellite
WHERE agency = 'ISRO';


-- Operation 10: Display only operational satellites
SELECT satellite_name, status
FROM Satellite
WHERE status = 'Operational';


-- Operation 11: Sort satellite records alphabetically (A to Z)
SELECT *
FROM Satellite
ORDER BY satellite_name ASC;


-- Operation 12: Sort satellite records in reverse alphabetical order
SELECT *
FROM Satellite
ORDER BY satellite_name DESC;


-- Operation 13: Search for satellite names beginning with C
SELECT *
FROM Satellite
WHERE satellite_name LIKE 'C%';


-- Operation 14: Count satellites belonging to each agency
SELECT agency, COUNT(*) AS satellite_count
FROM Satellite
GROUP BY agency;


-- Operation 15: Find the highest satellite ID
SELECT MAX(satellite_id) AS highest_satellite_id
FROM Satellite;


-- Operation 16: Delete satellite ID 2 as a demonstration of DELETE
-- WARNING: This removes RISAT-1 from the Satellite table
DELETE FROM Satellite
WHERE satellite_id = 2;


-- Operation 17: Display the final satellite records
SELECT * FROM Satellite;


-- Operation 18: Count the final number of satellite records
SELECT COUNT(*) AS final_satellite_count
FROM Satellite;
