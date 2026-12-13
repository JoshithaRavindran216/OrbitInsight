
-- =====================================================
-- ADBMS PROJECT: SATELLITEDB
-- PHASE 3: DATABASE DESIGN AND CONSTRAINTS
-- Purpose: Demonstrate relationships and data integrity
-- =====================================================

-- Operation 1: Select the project database
USE SatelliteDB;

-- Operation 2: Display the existing Satellite table structure
DESCRIBE Satellite;

-- Operation 3: Display the existing Mission table structure
DESCRIBE Mission;

-- Operation 4: Display the primary key of the Satellite table
SHOW KEYS FROM Satellite WHERE Key_name = 'PRIMARY';

-- Operation 5: Display the primary key of the Mission table
SHOW KEYS FROM Mission WHERE Key_name = 'PRIMARY';

-- Operation 6: Display the foreign key relationship of Mission
SELECT
    TABLE_NAME,
    COLUMN_NAME,
    CONSTRAINT_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'SatelliteDB'
  AND TABLE_NAME = 'Mission'
  AND REFERENCED_TABLE_NAME IS NOT NULL;

-- Operation 7: Create a table to store satellite sensor details
CREATE TABLE IF NOT EXISTS Sensor (
    sensor_id INT PRIMARY KEY,
    sensor_name VARCHAR(100) NOT NULL,
    satellite_id INT NOT NULL,
    sensor_type VARCHAR(50),
    CONSTRAINT fk_sensor_satellite
        FOREIGN KEY (satellite_id)
        REFERENCES Satellite(satellite_id)
);

-- Operation 8: Insert sensor details for existing satellites
INSERT IGNORE INTO Sensor
    (sensor_id, sensor_name, satellite_id, sensor_type)
VALUES
    (201, 'Panchromatic Camera', 1, 'Optical'),
    (202, 'Weather Imaging Sensor', 3, 'Meteorological');

-- Operation 9: Display all sensor records
SELECT * FROM Sensor;

-- Operation 10: Join satellite, mission, and sensor information
SELECT
    S.satellite_name,
    M.mission_name,
    M.launch_year,
    Se.sensor_name,
    Se.sensor_type
FROM Satellite S
LEFT JOIN Mission M
    ON S.satellite_id = M.satellite_id
LEFT JOIN Sensor Se
    ON S.satellite_id = Se.satellite_id;

-- Operation 11: Count sensors associated with each satellite
SELECT
    S.satellite_name,
    COUNT(Se.sensor_id) AS sensor_count
FROM Satellite S
LEFT JOIN Sensor Se
    ON S.satellite_id = Se.satellite_id
GROUP BY S.satellite_id, S.satellite_name;

-- Operation 12: Display the tables in the database
SHOW TABLES;

-- End of Phase 3
