SELECT type, COUNT(*) AS events, SUM(machine_failure) AS failures,
       AVG(process_temperature_k) AS avg_process_temperature,
       MAX(process_temperature_k) AS max_process_temperature,
       AVG(rotational_speed_rpm) AS avg_speed,
       SUM(machine_failure) / COUNT(*) AS failure_rate
FROM silver_events
GROUP BY type;

