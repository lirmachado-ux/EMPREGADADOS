CREATE CATALOG IF NOT EXISTS sismos;
CREATE SCHEMA IF NOT EXISTS sismos.bronze;
CREATE VOLUME IF NOT EXISTS sismos.bronze.landing;
CREATE VOLUME IF NOT EXISTS sismos.bronze.checkpoints;

SHOW VOLUMES IN sismos.bronze;
