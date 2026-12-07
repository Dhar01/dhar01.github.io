---
title: "psql: looking inside Postgres from the terminal"
date: 2025-09-03T11:30:03+06:00
lastmod: 2025-09-03T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What is the difference between a database, a schema and a table in Postgres?"
    - "What is a primary key, and why does almost every table need one?"
    - "What does NULL mean, and why is NULL = NULL not true?"
    - "What is a role in Postgres, and how is it related to a user?"
    - "Why does psql have its own backslash commands next to SQL?"
  intermediate:
    - "What is an index, and why does it make reads faster but writes slower?"
    - "What is a transaction, and what do atomicity, consistency, isolation and durability each promise?"
    - "Why might Postgres choose to read the whole table even when an index exists?"
    - "Why is opening a new connection to Postgres expensive, and what does that mean for an app under load?"
    - "How are DELETE, TRUNCATE and DROP different in what they remove and how they can be undone?"
  professional:
    - "How does MVCC let readers and writers avoid blocking each other, and why does it leave dead rows that VACUUM must clean up?"
    - "What are the transaction isolation levels, and which anomalies does each one still allow?"
    - "What is the write-ahead log, and how does it make crash recovery and replication possible?"
    - "How do row and table locks work, and how can two transactions end up in a deadlock?"
    - "What problem does a connection pooler solve, and what features break in transaction pooling mode?"
showToc: true
TocOpen: false
draft: false
tags: ["postgres", "linux"]
---

`psql` is the terminal client for PostgreSQL. Everything below works the same against a local server, a remote one or one running in Docker.

## Connect

```bash
psql -h localhost -p 5432 -U myuser -d mydb
psql "postgresql://myuser:secret@localhost:5432/mydb"   # same thing as one URL
sudo -u postgres psql                                   # local server, as the postgres superuser
docker exec -it pg psql -U postgres -d mydb             # Postgres running in a container named pg
```

To avoid typing the password every time, put it in `~/.pgpass` *(one line per server)* and make the file private:

```text
localhost:5432:mydb:myuser:secret
```

```bash
chmod 600 ~/.pgpass
```

Once inside, `\conninfo` tells you where you are connected.

## Find your way around

Commands starting with a backslash belong to `psql` itself, not to SQL, and need no semicolon.

| Command | Shows |
|---|---|
| `\l` | databases |
| `\c otherdb` | switch to another database |
| `\dn` | schemas |
| `\dt` | tables *(`\dt+` adds sizes)* |
| `\d orders` | columns, indexes and constraints of one table *(`\d+` for more)* |
| `\di` | indexes |
| `\dv` | views |
| `\df` | functions |
| `\du` | users / roles |
| `\dx` | installed extensions |
| `\?` | every psql command |
| `\h SELECT` | SQL syntax help |
| `\q` | quit |

## Look at the data

```sql
SELECT * FROM orders LIMIT 10;
SELECT count(*) FROM orders;
```

Wide rows are hard to read. Two fixes:

- `\x auto`: show a row as a vertical list when it doesn't fit the screen.
- Start psql with `PAGER="less -S" psql ...`: long lines scroll sideways instead of wrapping.

`\timing on` prints how long each query took.

## Sizes

```sql
SELECT pg_size_pretty(pg_database_size(current_database()));
SELECT pg_size_pretty(pg_total_relation_size('orders'));   -- table + its indexes
```

## Who is connected, and what are they running?

```sql
SELECT pid, usename, state, query_start, left(query, 60) AS query
FROM pg_stat_activity
WHERE datname = current_database();
```

Stop a stuck query by its `pid`:

```sql
SELECT pg_cancel_backend(12345);     -- cancel the query, keep the connection
SELECT pg_terminate_backend(12345);  -- close the whole connection
```

## Why is this query slow?

```sql
EXPLAIN SELECT * FROM orders WHERE total > 99;          -- the plan only
EXPLAIN ANALYZE SELECT * FROM orders WHERE total > 99;  -- runs it and shows real timings
```

Look for `Seq Scan` on a big table *(reading every row)* where you expected `Index Scan`. `EXPLAIN ANALYZE` really runs the statement, so wrap an `UPDATE` or `DELETE` in `BEGIN; ... ROLLBACK;` before analysing it.

## Look without touching

On a production database, make the session read-only first; any write will then fail instead of happening:

```sql
SET default_transaction_read_only = on;
```

## From scripts

```bash
psql -d mydb -c "SELECT count(*) FROM orders"      # run one query and exit
psql -d mydb -At -c "SELECT count(*) FROM orders"  # just the value, no table borders
psql -d mydb -f report.sql                          # run a file
```

Save a query's result as CSV *(written on your machine, not the server's)*:

```sql
\copy (SELECT * FROM orders WHERE total > 50) TO 'orders.csv' CSV HEADER
```

## Make it nicer by default

Settings in `~/.psqlrc` apply every time psql starts:

```text
\set QUIET 1
\x auto
\timing on
\pset null '∅'
\set QUIET 0
```

`\pset null` makes NULL visible, so you can tell it apart from an empty string.
