
-- =====================================================
-- ADBMS PROJECT: SATELLITEDB
-- PHASE 2: ADVANCED SQL OPERATIONS
-- Purpose: Analyze satellite and mission information
-- =====================================================

-- Operation 1: Select the project database
USE SatelliteDB;


-- Operation 2: Count satellites managed by each agency
SELECT agency, COUNT(*) AS satellite_count
FROM Satellite
GROUP BY agency;


-- Operation 3: Display agencies managing more than one satellite
SELECT agency, COUNT(*) AS satellite_count
FROM Satellite
GROUP BY agency
HAVING COUNT(*) > 1;


-- Operation 4: Find the earliest and latest mission launch years
SELECT
    MIN(launch_year) AS earliest_launch,
    MAX(launch_year) AS latest_launch
FROM Mission;


-- Operation 5: Calculate the average launch year of missions
SELECT AVG(launch_year) AS average_launch_year
FROM Mission;


-- Operation 6: Join satellites with their associated missions
SELECT
    Satellite.satellite_name,
    Mission.mission_name,
    Mission.launch_year
FROM Satellite
INNER JOIN Mission
    ON Satellite.satellite_id = Mission.satellite_id;


-- Operation 7: Display all satellites, including those without missions
SELECT
    Satellite.satellite_name,
    Mission.mission_name
FROM Satellite
LEFT JOIN Mission
    ON Satellite.satellite_id = Mission.satellite_id;


-- Operation 8: Find satellites launched for missions after 2010
SELECT satellite_name
FROM Satellite
WHERE satellite_id IN (
    SELECT satellite_id
    FROM Mission
    WHERE launch_year > 2010
);


-- Operation 9: Find satellites that have an associated mission
SELECT satellite_name
FROM Satellite
WHERE EXISTS (
    SELECT 1
    FROM Mission
    WHERE Mission.satellite_id = Satellite.satellite_id
);


-- Operation 10: Create a view combining satellite and mission details
CREATE OR REPLACE VIEW SatelliteMissionView AS
SELECT
    Satellite.satellite_id,
    Satellite.satellite_name,
    Satellite.agency,
    Satellite.status,
    Mission.mission_name,
    Mission.launch_year
FROM Satellite
LEFT JOIN Mission
    ON Satellite.satellite_id = Mission.satellite_id;


-- Operation 11: Display the combined information stored in the view
SELECT * FROM SatelliteMissionView;


-- Operation 12: Count missions associated with each satellite
SELECT
    Satellite.satellite_name,
    COUNT(Mission.mission_id) AS mission_count
FROM Satellite
LEFT JOIN Mission
    ON Satellite.satellite_id = Mission.satellite_id
GROUP BY Satellite.satellite_id, Satellite.satellite_name;


-- End of Phase 2
