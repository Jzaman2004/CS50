-- 13.sql: List the names of all people who starred in a movie in which Kevin Bacon also starred
-- Kevin Bacon born in 1958
SELECT DISTINCT people.name FROM people
JOIN stars AS costar_stars ON people.id = costar_stars.person_id
JOIN movies ON costar_stars.movie_id = movies.id
JOIN stars AS bacon_stars ON movies.id = bacon_stars.movie_id
JOIN people AS bacon ON bacon_stars.person_id = bacon.id
WHERE bacon.name = 'Kevin Bacon' AND bacon.birth = 1958
AND people.name != 'Kevin Bacon';
