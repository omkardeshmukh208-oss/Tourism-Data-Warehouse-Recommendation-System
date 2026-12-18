-- Tourism Data Warehouse: Star Schema
-- Database: tourism_dw

CREATE DATABASE IF NOT EXISTS tourism_dw;
USE tourism_dw;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS FactTouristVisits;
DROP TABLE IF EXISTS DimTime;
DROP TABLE IF EXISTS DimTravelType;
DROP TABLE IF EXISTS DimSeason;
DROP TABLE IF EXISTS DimLocation;
DROP TABLE IF EXISTS DimTourist;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE DimTourist (
    tourist_key INT AUTO_INCREMENT PRIMARY KEY,
    tourist_id VARCHAR(20) NOT NULL UNIQUE,
    tourist_name VARCHAR(120) NOT NULL,
    age INT NOT NULL,
    gender VARCHAR(20) NOT NULL,
    city VARCHAR(80) NOT NULL,
    state VARCHAR(80) NOT NULL,
    country VARCHAR(80) NOT NULL
);

CREATE TABLE DimLocation (
    location_key INT AUTO_INCREMENT PRIMARY KEY,
    destination VARCHAR(100) NOT NULL UNIQUE,
    destination_state VARCHAR(100) NOT NULL,
    destination_country VARCHAR(80) NOT NULL DEFAULT 'India'
);

CREATE TABLE DimSeason (
    season_key INT AUTO_INCREMENT PRIMARY KEY,
    season_name VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE DimTravelType (
    travel_type_key INT AUTO_INCREMENT PRIMARY KEY,
    travel_type_name VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE DimTime (
    time_key INT AUTO_INCREMENT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    day_number INT NOT NULL,
    month_number INT NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    quarter_number INT NOT NULL,
    year_number INT NOT NULL
);

CREATE TABLE FactTouristVisits (
    visit_key BIGINT AUTO_INCREMENT PRIMARY KEY,
    tourist_key INT NOT NULL,
    location_key INT NOT NULL,
    season_key INT NOT NULL,
    travel_type_key INT NOT NULL,
    time_key INT NOT NULL,
    budget DECIMAL(10, 2) NOT NULL,
    hotel_rating DECIMAL(3, 1) NOT NULL,
    days_spent INT NOT NULL,
    trip_rating DECIMAL(3, 1) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_fact_tourist
        FOREIGN KEY (tourist_key) REFERENCES DimTourist(tourist_key)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_fact_location
        FOREIGN KEY (location_key) REFERENCES DimLocation(location_key)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_fact_season
        FOREIGN KEY (season_key) REFERENCES DimSeason(season_key)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_fact_travel_type
        FOREIGN KEY (travel_type_key) REFERENCES DimTravelType(travel_type_key)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_fact_time
        FOREIGN KEY (time_key) REFERENCES DimTime(time_key)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE INDEX idx_fact_location ON FactTouristVisits(location_key);
CREATE INDEX idx_fact_time ON FactTouristVisits(time_key);
CREATE INDEX idx_fact_season ON FactTouristVisits(season_key);
CREATE INDEX idx_fact_travel_type ON FactTouristVisits(travel_type_key);

-- Sample OLAP Query 1: Top destinations by visits and revenue
SELECT
    dl.destination,
    COUNT(*) AS total_visits,
    SUM(f.budget) AS total_budget,
    ROUND(AVG(f.trip_rating), 2) AS average_rating
FROM FactTouristVisits f
JOIN DimLocation dl ON f.location_key = dl.location_key
GROUP BY dl.destination
ORDER BY total_visits DESC;

-- Sample OLAP Query 2: Seasonal tourism demand
SELECT
    ds.season_name,
    COUNT(*) AS visits,
    ROUND(AVG(f.budget), 2) AS average_budget
FROM FactTouristVisits f
JOIN DimSeason ds ON f.season_key = ds.season_key
GROUP BY ds.season_name
ORDER BY visits DESC;

-- Sample OLAP Query 3: Yearly trend by destination
SELECT
    dt.year_number,
    dl.destination,
    COUNT(*) AS visits,
    ROUND(AVG(f.trip_rating), 2) AS average_rating
FROM FactTouristVisits f
JOIN DimTime dt ON f.time_key = dt.time_key
JOIN DimLocation dl ON f.location_key = dl.location_key
GROUP BY dt.year_number, dl.destination
ORDER BY dt.year_number, visits DESC;

-- Sample OLAP Query 4: Travel type performance
SELECT
    dtt.travel_type_name,
    COUNT(*) AS visits,
    ROUND(AVG(f.days_spent), 2) AS average_days,
    ROUND(AVG(f.hotel_rating), 2) AS average_hotel_rating
FROM FactTouristVisits f
JOIN DimTravelType dtt ON f.travel_type_key = dtt.travel_type_key
GROUP BY dtt.travel_type_name
ORDER BY visits DESC;
