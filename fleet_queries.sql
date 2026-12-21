create database fleet_db
use fleet_db
SELECT COUNT(*) AS total_rows, COUNT(DISTINCT asset_id) AS total_assets
FROM defence_fleet_maintenance;
SHOW TABLES;

USE fleet_db;
#query 1
SELECT
    equipment_category,
    COUNT(*) AS total_vehicles,
    ROUND(AVG(maintenance_required_30d) * 100, 1)
        AS maintenance_rate_percentage
FROM defence_fleet_maintenance
GROUP BY equipment_category
ORDER BY maintenance_rate_percentage DESC;
#query2
SELECT
    equipment_category,
    COUNT(*) AS total_vehicles,
    ROUND(AVG(maintenance_required_30d) * 100, 1)
        AS maintenance_rate_percentage
FROM defence_fleet_maintenance
GROUP BY equipment_category
ORDER BY maintenance_rate_percentage DESC;

#query3 maintenenace rate by fault 
SELECT CASE
           WHEN fault_count_90d = 0 THEN '1 - None'
           WHEN fault_count_90d BETWEEN 1 AND 2 THEN '2 - Some'
           ELSE '3 - High faults'
       END AS fault_group,
       COUNT(*) AS records,
       ROUND(AVG(maintenance_required_30d) * 100, 1) AS maintenance_rate_pct
FROM defence_fleet_maintenance
GROUP BY fault_group
ORDER BY fault_group;

#top 5 highest priority record 
SELECT asset_id, equipment_category, fault_count_90d,
       downtime_hours, maintenance_required_30d
FROM defence_fleet_maintenance
WHERE fault_count_90d >= 5
ORDER BY fault_count_90d DESC, downtime_hours DESC
LIMIT 5;