-- The U device in ANSI SQL / SQLite 3.
-- SQL's native 1, 0, NULL follow Kleene's strong 3-valued tables for NOT, AND, OR.
-- U adds the u_guard table: a u must name a non-empty observation or the CHECK constraint refuses it.
-- PROVENANCE.md records contributions. Equal tables do not prove authorship.

CREATE TEMP TABLE u_guard (
  why TEXT NOT NULL CHECK (length(trim(why)) > 0)
);
INSERT INTO u_guard VALUES ('a measurement of the named condition would settle it');
-- A bare u: the CHECK refuses both rows, so one row stays and u_guard below reads 1.
INSERT OR IGNORE INTO u_guard VALUES (''), ('   ');

WITH faces(ord, face, val) AS (
  VALUES (1, '1', 1), (2, '0', 0), (3, 'u', NULL)
),
not_part AS (
  SELECT group_concat(COALESCE(CAST(NOT val AS TEXT), 'u'), '') AS s
  FROM (SELECT val FROM faces ORDER BY ord)
),
and_part AS (
  SELECT group_concat(COALESCE(CAST((a.val AND b.val) AS TEXT), 'u'), '') AS s
  FROM (SELECT a.ord AS aord, b.ord AS bord FROM faces a CROSS JOIN faces b ORDER BY a.ord, b.ord)
  JOIN faces a ON a.ord = aord JOIN faces b ON b.ord = bord
),
or_part AS (
  SELECT group_concat(COALESCE(CAST((a.val OR b.val) AS TEXT), 'u'), '') AS s
  FROM (SELECT a.ord AS aord, b.ord AS bord FROM faces a CROSS JOIN faces b ORDER BY a.ord, b.ord)
  JOIN faces a ON a.ord = aord JOIN faces b ON b.ord = bord
),
guard_part AS (
  SELECT CASE WHEN (SELECT count(*) FROM u_guard) = 1 THEN '1' ELSE '0' END AS s
),
computed AS (
  SELECT (not_part.s || and_part.s || or_part.s || guard_part.s) AS tape,
         '01u10u000u0u11110u1uu1' AS known
  FROM not_part, and_part, or_part, guard_part
)
SELECT 'tape       ' || tape || char(10) ||
       'known      ' || known || char(10) ||
       'match      ' || (CASE WHEN tape = known THEN '1' ELSE '0' END) || char(10) ||
       'all is     ' || COALESCE(CAST((NULL OR (NOT NULL)) AS TEXT), 'u') || char(10) ||
       'and isn''t  ' || COALESCE(CAST((NULL AND (NOT NULL)) AS TEXT), 'u')
FROM computed;
