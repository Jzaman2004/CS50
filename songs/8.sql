-- 8.sql: List the names of the songs that feature other artists (have "feat." in the name)
SELECT name FROM songs WHERE name LIKE '%feat.%';
