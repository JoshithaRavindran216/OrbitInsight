
-- =====================================================
-- ADBMS PROJECT: SATELLITEDB
-- PHASE 4: SATELLITE DATA ANALYSIS
-- Purpose: Generate useful reports from the database
-- Note: Current records are illustrative sample data
-- =====================================================

-- Operation 1: Select the project database
USE SatelliteDB;

-- Operation 2: Display all satellites and their status
SELECT
    satellite_id,
    satellite_name,
    agency,
    status
FROM Satellite
ORDER BY satellite_name;

-- Operation 3: Summarize satellites by operational status
SELECT
    status,
    COUNT(*) AS satellite_count
FROM Satellite
GROUP BY status;

-- Operation 4: Display missions in launch-year order
SELECT
    mission_name,
    launch_year,
    satellite_id
FROM Mission
ORDER BY launch_year ASC;

-- Operation 5: Find the number of missions per launch year
SELECT
    launch_year,
    COUNT(*) AS mission_count
FROM Mission
GROUP BY launch_year
ORDER BY launch_year;

-- Operation 6: Display complete satellite, mission, and sensor details
SELECT
    S.satellite_name,
    S.agency,
    S.status,
    M.mission_name,
    M.launch_year,
    Se.sensor_name,
    Se.sensor_type
FROM Satellite S
LEFT JOIN Mission M
    ON S.satellite_id = M.satellite_id
LEFT JOIN Sensor Se
    ON S.satellite_id = Se.satellite_id
ORDER BY S.satellite_name;

-- Operation 7: Identify satellites with no associated mission
SELECT
    S.satellite_id,
    S.satellite_name
FROM Satellite S
LEFT JOIN Mission M
    ON S.satellite_id = M.satellite_id
WHERE M.mission_id IS NULL;

-- Operation 8: Display missions launched after 2010
SELECT
    mission_name,
    launch_year
FROM Mission
WHERE launch_year > 2010
ORDER BY launch_year;

-- Operation 9: Find the earliest mission launch year
SELECT MIN(launch_year) AS earliest_launch_year
FROM Mission;

-- Operation 10: Generate a summary of missions and sensors per satellite
SELECT
    S.satellite_name,
    COUNT(DISTINCT M.mission_id) AS mission_count,
    COUNT(DISTINCT Se.sensor_id) AS sensor_count
FROM Satellite S
LEFT JOIN Mission M
    ON S.satellite_id = M.satellite_id
LEFT JOIN Sensor Se
    ON S.satellite_id = Se.satellite_id
GROUP BY S.satellite_id, S.satellite_name
ORDER BY S.satellite_name;

-- Operation 11: Display the database tables
SHOW TABLES;

-- End of Phase 4
