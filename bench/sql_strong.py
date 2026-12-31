#!/usr/bin/env python3
"""Strong relational baseline for cases_v2.json (rules: SPEC_v2.md). SQLite only.

    python3 sql_strong.py                      # writes answers_sqlstrong_v2.csv
    python3 sql_strong.py CASES.json OUT.csv   # same, on another file

Python stores each case's JSON text in one table, runs the SQL below in order, and
writes the result. It never looks at a date, a record or an answer.

Truth values: every yes/no/unknown below is a SQL truth value, 1 / 0 / NULL.
Two idioms carry most of the rules:
  * AND, OR, NOT are three-valued in SQL already (NULL AND 0 is 0; NULL AND 1 is NULL).
  * `1 IN (SELECT t ...)` is a three-valued "there exists": 1 if some t is 1, else NULL
    if some t is NULL, else 0; and 0 on an empty set.
"""
import csv
import json
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ============================================================ SCHEMA
# Day-independent rejection rules (1-8) are constraints: CHECKs where one row can see
# the fault, triggers where it takes two tables. A date is stored as the earliest and
# latest day it can be: equal if exact, one or both NULL if a limit or the date is missing.
SCHEMA = """
CREATE TABLE raw_case (
  case_id TEXT PRIMARY KEY,
  seq     INTEGER NOT NULL UNIQUE,
  doc     TEXT NOT NULL CHECK (json_valid(doc))
);
CREATE TABLE date_value (                       -- every date value a case uses
  case_id    TEXT NOT NULL REFERENCES raw_case,
  ref        TEXT NOT NULL,                     -- 'd1', 'b1' or '["d1","d2"]'
  earliest   TEXT,
  latest     TEXT,
  second_day TEXT,                              -- the other date of a two-date record
  PRIMARY KEY (case_id, ref),
  CONSTRAINT rule1_one_date CHECK (second_day = earliest),
  CONSTRAINT rule6_limits_in_order CHECK (earliest <= latest)
);
CREATE TABLE trial (
  case_id TEXT NOT NULL REFERENCES raw_case,
  id      TEXT NOT NULL,
  PRIMARY KEY (case_id, id)
);
CREATE TABLE finding (
  case_id     TEXT NOT NULL REFERENCES raw_case,
  id          TEXT NOT NULL,
  public_lo   TEXT,
  public_hi   TEXT,
  trial       TEXT,
  appearances INTEGER,                          -- kept, never used in an answer
  PRIMARY KEY (case_id, id),
  FOREIGN KEY (case_id, trial) REFERENCES trial (case_id, id)
);
CREATE TABLE independent_pair (                 -- one row per pair, smaller id first
  case_id TEXT NOT NULL,
  a       TEXT NOT NULL,
  b       TEXT NOT NULL,
  PRIMARY KEY (case_id, a, b),
  FOREIGN KEY (case_id, a) REFERENCES finding (case_id, id),
  FOREIGN KEY (case_id, b) REFERENCES finding (case_id, id)
);
CREATE TRIGGER rule5_not_same_trial BEFORE INSERT ON independent_pair
WHEN (SELECT x.trial = y.trial FROM finding x JOIN finding y USING (case_id)
      WHERE case_id = NEW.case_id AND x.id = NEW.a AND y.id = NEW.b)
BEGIN SELECT RAISE(IGNORE); END;
CREATE TABLE state (
  case_id   TEXT NOT NULL REFERENCES raw_case,
  id        TEXT NOT NULL,
  begins_lo TEXT,
  begins_hi TEXT,
  has_end   INTEGER NOT NULL CHECK (has_end IN (0, 1)),
  ends_lo   TEXT,
  ends_hi   TEXT,
  is_open   INTEGER NOT NULL CHECK (is_open IN (0, 1)),
  line      TEXT,
  PRIMARY KEY (case_id, id),
  CONSTRAINT rule3_open_has_no_end CHECK (NOT (is_open AND has_end)),
  CONSTRAINT rule4_ends_after_it_begins
    CHECK (NOT (begins_lo = begins_hi AND ends_lo = ends_hi AND ends_lo <= begins_lo))
);
CREATE TABLE entry (
  case_id   TEXT NOT NULL REFERENCES raw_case,
  id        TEXT NOT NULL,
  opened_lo TEXT,
  opened_hi TEXT,
  describes TEXT,
  PRIMARY KEY (case_id, id),
  FOREIGN KEY (case_id, describes) REFERENCES state (case_id, id)
);
CREATE TABLE relies_on (
  case_id TEXT NOT NULL,
  entry   TEXT NOT NULL,
  finding TEXT NOT NULL,
  PRIMARY KEY (case_id, entry, finding),
  FOREIGN KEY (case_id, entry)   REFERENCES entry   (case_id, id),
  FOREIGN KEY (case_id, finding) REFERENCES finding (case_id, id)
);
CREATE TRIGGER rule8_no_evidence_from_the_future BEFORE INSERT ON relies_on
WHEN (SELECT opened_lo = opened_hi AND public_lo = public_hi AND public_lo > opened_lo
      FROM entry e JOIN finding f USING (case_id)
      WHERE case_id = NEW.case_id AND e.id = NEW.entry AND f.id = NEW.finding)
BEGIN SELECT RAISE(IGNORE); END;
CREATE TABLE approval (
  case_id      TEXT NOT NULL REFERENCES raw_case,
  id           TEXT NOT NULL,
  effective_lo TEXT,
  effective_hi TEXT,
  recorded_lo  TEXT,
  recorded_hi  TEXT,
  also_notice  INTEGER NOT NULL,
  PRIMARY KEY (case_id, id),
  CONSTRAINT rule7_not_also_a_notice CHECK (also_notice = 0)
);
CREATE TABLE notice (
  case_id     TEXT NOT NULL REFERENCES raw_case,
  id          TEXT NOT NULL,
  public_lo   TEXT,
  public_hi   TEXT,
  recorded_lo TEXT,
  recorded_hi TEXT,
  revises     TEXT NOT NULL,
  is_current  INTEGER NOT NULL CHECK (is_current IN (0, 1)),
  approval    TEXT,                             -- kept, never used in an answer
  PRIMARY KEY (case_id, id),
  FOREIGN KEY (case_id, revises)  REFERENCES finding  (case_id, id),
  FOREIGN KEY (case_id, approval) REFERENCES approval (case_id, id)
);
CREATE INDEX notice_by_finding ON notice (case_id, revises);
CREATE TABLE correction (
  case_id      TEXT NOT NULL,
  notice       TEXT NOT NULL,
  corrected_by TEXT NOT NULL,
  PRIMARY KEY (case_id, notice, corrected_by),
  FOREIGN KEY (case_id, notice)       REFERENCES notice (case_id, id),
  FOREIGN KEY (case_id, corrected_by) REFERENCES notice (case_id, id)
);
CREATE TRIGGER rule2_current_has_no_correction BEFORE INSERT ON correction
WHEN (SELECT is_current FROM notice WHERE case_id = NEW.case_id AND id = NEW.notice)
BEGIN SELECT RAISE(IGNORE); END;
CREATE TABLE question (
  id      TEXT PRIMARY KEY,
  seq     INTEGER NOT NULL UNIQUE,
  case_id TEXT NOT NULL REFERENCES raw_case,
  c       TEXT NOT NULL,                        -- the question day, as a date
  ask     TEXT NOT NULL CHECK (ask IN ('file', 'review', 'supported', 'holds',
                                       'unlisted', 'stale', 'ahead', 'silent')),
  about   TEXT,
  CHECK ((ask = 'file') = (about IS NULL))
);
CREATE TABLE as_of (                            -- each case on each day it is asked about
  case_id TEXT NOT NULL REFERENCES raw_case,
  c       TEXT NOT NULL,
  PRIMARY KEY (case_id, c)
) WITHOUT ROWID;
CREATE TABLE refused_row (                      -- rows the constraints would not take
  case_id TEXT NOT NULL REFERENCES raw_case,
  kind    TEXT NOT NULL,
  record  TEXT NOT NULL,
  PRIMARY KEY (case_id, kind, record)
);
CREATE TABLE verdict (
  question_id TEXT PRIMARY KEY REFERENCES question,
  truth       INTEGER CHECK (truth IN (0, 1))   -- NULL is "unknown"
);
"""

# ============================================================ LANDING VIEWS
# The file as delivered, faults and all, read from the JSON text with SQL.
LANDING = """
CREATE VIEW landed_day AS
SELECT case_id, j.key AS ref, j.value AS day
FROM raw_case, json_each(doc, '$.days') j;

CREATE VIEW landed_date AS
SELECT case_id, ref, day AS earliest, day AS latest, NULL AS second_day FROM landed_day
UNION ALL
SELECT r.case_id, j.key, lo.day, hi.day, NULL
FROM raw_case r, json_each(r.doc, '$.bounded') j
LEFT JOIN landed_day lo ON lo.case_id = r.case_id AND lo.ref = j.value ->> 'not_before'
LEFT JOIN landed_day hi ON hi.case_id = r.case_id AND hi.ref = j.value ->> 'not_after'
UNION                                           -- UNION: the same pair may occur twice
SELECT r.case_id, t.value, d1.day, d1.day, d2.day
FROM raw_case r, json_tree(r.doc) t
LEFT JOIN landed_day d1 ON d1.case_id = r.case_id AND d1.ref = t.value ->> 0
LEFT JOIN landed_day d2 ON d2.case_id = r.case_id AND d2.ref = t.value ->> 1
WHERE t.type = 'array'
  AND t.key IN ('public', 'recorded', 'opened', 'effective', 'begins', 'ends');

CREATE VIEW landed_pair AS
SELECT DISTINCT case_id, min(j.value ->> 0, j.value ->> 1) AS a,
                         max(j.value ->> 0, j.value ->> 1) AS b
FROM raw_case, json_each(doc, '$.independent') j;

CREATE VIEW landed_state AS
SELECT case_id, j.value ->> 'id' AS id, j.value ->> 'begins' AS begins,
       j.value ->> 'ends' AS ends, j.value ->> 'open' AS is_open, j.value ->> 'line' AS line
FROM raw_case, json_each(doc, '$.states') j;

CREATE VIEW landed_reliance AS
SELECT DISTINCT case_id, e.value ->> 'id' AS entry, f.value AS finding
FROM raw_case, json_each(doc, '$.entries') e, json_each(e.value, '$.relies_on') f;

CREATE VIEW landed_approval AS
SELECT case_id, j.value ->> 'id' AS id, j.value ->> 'effective' AS effective,
       j.value ->> 'recorded' AS recorded, j.value ->> 'also_notice' AS also_notice
FROM raw_case, json_each(doc, '$.approvals') j;

CREATE VIEW landed_correction AS                -- json_each reads one name or a list alike
SELECT DISTINCT case_id, n.value ->> 'id' AS notice, x.value AS corrected_by
FROM raw_case, json_each(doc, '$.notices') n, json_each(n.value, '$.corrected_by') x
WHERE x.value IS NOT NULL;
"""

# ============================================================ LOAD
# INSERT OR IGNORE lets the constraints throw out exactly the faulty rows; the last
# statement writes down which ones are missing. One missing row refuses the whole file.
LOAD = """
INSERT OR IGNORE INTO date_value SELECT * FROM landed_date;

INSERT INTO trial
SELECT case_id, j.value FROM raw_case, json_each(doc, '$.trials') j;

INSERT INTO finding
SELECT r.case_id, j.value ->> 'id', p.earliest, p.latest,
       j.value ->> 'trial', j.value ->> 'appearances'
FROM raw_case r, json_each(r.doc, '$.findings') j
LEFT JOIN date_value p ON p.case_id = r.case_id AND p.ref = j.value ->> 'public';

INSERT INTO independent_pair SELECT * FROM landed_pair;

INSERT OR IGNORE INTO state
SELECT s.case_id, s.id, b.earliest, b.latest, s.ends IS NOT NULL, e.earliest, e.latest,
       s.is_open, s.line
FROM landed_state s
LEFT JOIN date_value b ON b.case_id = s.case_id AND b.ref = s.begins
LEFT JOIN date_value e ON e.case_id = s.case_id AND e.ref = s.ends;

INSERT INTO entry
SELECT r.case_id, j.value ->> 'id', o.earliest, o.latest, s.id
FROM raw_case r, json_each(r.doc, '$.entries') j
LEFT JOIN date_value o ON o.case_id = r.case_id AND o.ref = j.value ->> 'opened'
LEFT JOIN state s ON s.case_id = r.case_id AND s.id = j.value ->> 'describes';

INSERT INTO relies_on SELECT * FROM landed_reliance;

INSERT OR IGNORE INTO approval
SELECT a.case_id, a.id, e.earliest, e.latest, r.earliest, r.latest, a.also_notice
FROM landed_approval a
LEFT JOIN date_value e ON e.case_id = a.case_id AND e.ref = a.effective
LEFT JOIN date_value r ON r.case_id = a.case_id AND r.ref = a.recorded;

INSERT INTO notice
SELECT c.case_id, j.value ->> 'id', p.earliest, p.latest, r.earliest, r.latest,
       j.value ->> 'revises', j.value ->> 'current', a.id
FROM raw_case c, json_each(c.doc, '$.notices') j
LEFT JOIN date_value p ON p.case_id = c.case_id AND p.ref = j.value ->> 'public'
LEFT JOIN date_value r ON r.case_id = c.case_id AND r.ref = j.value ->> 'recorded'
LEFT JOIN approval a ON a.case_id = c.case_id AND a.id = j.value ->> 'approval';

INSERT INTO correction SELECT * FROM landed_correction;

INSERT INTO question
SELECT j.value ->> 'id', row_number() OVER (ORDER BY r.seq, j.key), r.case_id, d.day,
       j.value ->> 'ask', j.value ->> 'about'
FROM raw_case r, json_each(r.doc, '$.questions') j
LEFT JOIN landed_day d ON d.case_id = r.case_id AND d.ref = j.value ->> 'day';

INSERT INTO as_of SELECT DISTINCT case_id, c FROM question;

INSERT INTO refused_row
SELECT case_id, 'date (rule 1 or 6)', ref FROM
  (SELECT case_id, ref FROM landed_date EXCEPT SELECT case_id, ref FROM date_value)
UNION ALL
SELECT case_id, 'state (rule 3 or 4)', id FROM
  (SELECT case_id, id FROM landed_state EXCEPT SELECT case_id, id FROM state)
UNION ALL
SELECT case_id, 'approval (rule 7)', id FROM
  (SELECT case_id, id FROM landed_approval EXCEPT SELECT case_id, id FROM approval)
UNION ALL
SELECT case_id, 'correction (rule 2)', notice || ' by ' || corrected_by FROM
  (SELECT * FROM landed_correction EXCEPT SELECT * FROM correction)
UNION ALL
SELECT case_id, 'independence (rule 5)', a || ' and ' || b FROM
  (SELECT * FROM landed_pair EXCEPT SELECT * FROM independent_pair)
UNION ALL
SELECT case_id, 'reliance (rule 8)', entry || ' on ' || finding FROM
  (SELECT * FROM landed_reliance EXCEPT SELECT * FROM relies_on);
"""

# ============================================================ VIEWS
# One row per record per question day c. A date column x becomes a truth value:
# 1 = by, 0 = after, NULL = unplaced.
VIEWS = """
CREATE VIEW notice_on AS                        -- counts: 1 counts, 0 ruled out, NULL undetermined
SELECT case_id, c, id, revises,
       CASE WHEN public_hi <= c THEN 1 WHEN public_lo > c THEN 0 END
       AND CASE WHEN recorded_hi <= c THEN 1 WHEN recorded_lo > c THEN 0 END
       AND (is_current OR NOT
            CASE WHEN EXISTS (SELECT 1 FROM correction x
                              WHERE x.case_id = n.case_id AND x.notice = n.id)
            THEN 1 IN (SELECT CASE WHEN k.recorded_hi <= c THEN 1 WHEN k.recorded_lo > c THEN 0 END
                       FROM correction x
                       JOIN notice k ON k.case_id = x.case_id AND k.id = x.corrected_by
                       WHERE x.case_id = n.case_id AND x.notice = n.id)
            END) AS counts                      -- no correction listed: NULL, not 0
FROM as_of JOIN notice n USING (case_id);

CREATE VIEW finding_on AS                       -- touched: some notice revising it counts
SELECT case_id, c, id,
       CASE WHEN public_hi <= c THEN 1 WHEN public_lo > c THEN 0 END AS is_public,
       1 IN (SELECT counts FROM notice_on n
             WHERE n.case_id = f.case_id AND n.c = a.c AND n.revises = f.id) AS touched
FROM as_of a JOIN finding f USING (case_id);

CREATE VIEW independent_of AS                   -- the listing works both ways
SELECT case_id, a AS g, b AS f FROM independent_pair
UNION ALL
SELECT case_id, b, a FROM independent_pair;

CREATE VIEW state_on AS
SELECT case_id, c, id, line, begun, ended, begun AND (is_open OR NOT ended) AS holds
FROM (SELECT case_id, c, id, line, is_open,
             CASE WHEN begins_hi <= c THEN 1 WHEN begins_lo > c THEN 0 END AS begun,
             CASE WHEN ends_hi <= c THEN 1 WHEN ends_lo > c THEN 0 END AS ended
      FROM as_of JOIN state USING (case_id));

CREATE VIEW approval_on AS
SELECT case_id, c, id,
       CASE WHEN effective_hi <= c THEN 1 WHEN effective_lo > c THEN 0 END
       AND NOT CASE WHEN recorded_hi <= c THEN 1 WHEN recorded_lo > c THEN 0 END AS unlisted
FROM as_of JOIN approval USING (case_id);

CREATE VIEW entry_on AS                         -- basis: an untouched, corroborating finding
SELECT case_id, c, id, describes,
       CASE WHEN opened_hi <= c THEN 1 WHEN opened_lo > c THEN 0 END AS opened,
       -- NULLIF: a finding not yet public blocks a "yes" but is no reason for a "no"
       1 IN (SELECT NULLIF(f.is_public, 0) AND f.touched
             FROM relies_on r
             JOIN finding_on f ON f.case_id = r.case_id AND f.c = a.c AND f.id = r.finding
             WHERE r.case_id = e.case_id AND r.entry = e.id) AS challenged,
       1 IN (SELECT g.is_public AND NOT g.touched
                    AND 1 IN (SELECT f.is_public AND f.touched
                              FROM independent_of i
                              JOIN finding_on f ON f.case_id = i.case_id AND f.c = a.c AND f.id = i.f
                              WHERE i.case_id = g.case_id AND i.g = g.id)
             FROM relies_on r
             JOIN finding_on g ON g.case_id = r.case_id AND g.c = a.c AND g.id = r.finding
             WHERE r.case_id = e.case_id AND r.entry = e.id) AS basis
FROM as_of a JOIN entry e USING (case_id);

CREATE VIEW entry_state_on AS                   -- an entry beside the state it describes
SELECT e.case_id, e.c, e.id, e.opened AND e.challenged AS review, s.holds,
       CASE WHEN e.opened AND s.ended THEN 1
            WHEN NOT e.opened OR s.holds OR NOT s.begun THEN 0 END AS stale
FROM entry_on e
JOIN state_on s ON s.case_id = e.case_id AND s.c = e.c AND s.id = e.describes;

CREATE VIEW rejected_on AS                      -- constraints (any day), then 4b, 8b, 9 (that day)
SELECT a.case_id, a.c, r.kind AS reason FROM as_of a JOIN refused_row r USING (case_id)
UNION ALL
SELECT case_id, c, 'rule 4b' FROM state_on WHERE ended AND NOT begun
UNION ALL
SELECT e.case_id, e.c, 'rule 8b'
FROM entry_on e
JOIN relies_on r ON r.case_id = e.case_id AND r.entry = e.id
JOIN finding_on f ON f.case_id = r.case_id AND f.c = e.c AND f.id = r.finding
WHERE e.opened AND NOT f.is_public
UNION ALL
SELECT case_id, c, 'rule 9' FROM state_on
WHERE holds AND line IS NOT NULL
GROUP BY case_id, c, line HAVING count(*) > 1;

CREATE VIEW answer AS
SELECT q.seq, q.id AS question_id,
       CASE WHEN q.ask = 'file' THEN CASE WHEN v.truth THEN 'accept' ELSE 'reject' END
            WHEN NOT f.truth THEN 'reject'
            WHEN v.question_id IS NULL THEN NULL  -- unanswered: an error, never "unknown"
            WHEN v.truth THEN 'yes'
            WHEN NOT v.truth THEN 'no'
            ELSE 'unknown' END AS answer
FROM question q
LEFT JOIN verdict v ON v.question_id = q.id
LEFT JOIN (SELECT case_id, c, NOT EXISTS (SELECT 1 FROM file_rejected x
                                          WHERE x.case_id = a.case_id AND x.c = a.c) AS truth
           FROM as_of a) f ON f.case_id = q.case_id AND f.c = q.c;
"""

# ============================================================ QUERIES, one per question type
# `file` runs first and keeps its result, since every other answer depends on it.
QUERIES = {
    "file": """
CREATE TABLE file_rejected AS SELECT DISTINCT case_id, c FROM rejected_on;
INSERT INTO verdict
SELECT q.id, x.c IS NULL
FROM question q LEFT JOIN file_rejected x ON x.case_id = q.case_id AND x.c = q.c
WHERE q.ask = 'file';
""",
    "review": """
INSERT INTO verdict
SELECT q.id, e.opened AND e.challenged
FROM question q JOIN entry_on e ON e.case_id = q.case_id AND e.c = q.c AND e.id = q.about
WHERE q.ask = 'review';
""",
    "supported": """
INSERT INTO verdict
SELECT q.id, e.opened AND e.challenged AND e.basis
FROM question q JOIN entry_on e ON e.case_id = q.case_id AND e.c = q.c AND e.id = q.about
WHERE q.ask = 'supported';
""",
    "holds": """
INSERT INTO verdict
SELECT q.id, s.holds
FROM question q JOIN state_on s ON s.case_id = q.case_id AND s.c = q.c AND s.id = q.about
WHERE q.ask = 'holds';
""",
    "unlisted": """
INSERT INTO verdict
SELECT q.id, a.unlisted
FROM question q JOIN approval_on a ON a.case_id = q.case_id AND a.c = q.c AND a.id = q.about
WHERE q.ask = 'unlisted';
""",
    "stale": """
INSERT INTO verdict
SELECT q.id, e.stale
FROM question q JOIN entry_state_on e ON e.case_id = q.case_id AND e.c = q.c AND e.id = q.about
WHERE q.ask = 'stale';
""",
    "ahead": """
INSERT INTO verdict
SELECT q.id, e.review AND e.holds
FROM question q JOIN entry_state_on e ON e.case_id = q.case_id AND e.c = q.c AND e.id = q.about
WHERE q.ask = 'ahead';
""",
    "silent": """
INSERT INTO verdict
SELECT q.id, e.stale AND NOT e.review
FROM question q JOIN entry_state_on e ON e.case_id = q.case_id AND e.c = q.c AND e.id = q.about
WHERE q.ask = 'silent';
""",
}


def run(cases_path):
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    db.executescript(LANDING)
    with open(cases_path, encoding="utf-8") as fh:
        db.executemany("INSERT INTO raw_case VALUES (?, ?, ?)",
                       ((c["id"], i, json.dumps(c)) for i, c in enumerate(json.load(fh))))
    db.commit()
    db.executescript(LOAD)
    db.executescript(VIEWS)
    for sql in QUERIES.values():
        db.executescript(sql)
    return db


def main():
    cases = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cases_v2.json")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "answers_sqlstrong_v2.csv")
    rows = run(cases).execute("SELECT question_id, answer FROM answer ORDER BY seq").fetchall()
    if any(a is None for _, a in rows):
        sys.exit("a question got no answer; nothing written")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("question_id", "answer"))
        w.writerows(rows)
    print(len(rows), "answers written to", out)


if __name__ == "__main__":
    main()
