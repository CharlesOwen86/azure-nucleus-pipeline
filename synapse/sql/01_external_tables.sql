-- Synapse serverless: gold CSVs in ADLS. No keys in this file.
-- Create the database and a managed identity credential on the workspace first.

CREATE DATABASE IF NOT EXISTS harborline;
GO

USE harborline;
GO

IF NOT EXISTS (SELECT 1 FROM sys.external_data_sources WHERE name = 'gold_adls')
BEGIN
    CREATE EXTERNAL DATA SOURCE gold_adls
    WITH (
        LOCATION = 'https://stnucleuslake.dfs.core.windows.net/gold'
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.external_file_formats WHERE name = 'csv_utf8')
BEGIN
    CREATE EXTERNAL FILE FORMAT csv_utf8
    WITH (
        FORMAT_TYPE = DELIMITEDTEXT,
        FORMAT_OPTIONS (FIELD_TERMINATOR = ',', STRING_DELIMITER = '"', FIRST_ROW = 2)
    );
END
GO
