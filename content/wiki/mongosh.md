---
title: "mongosh: looking inside MongoDB from the terminal"
date: 2025-12-11T11:30:03+06:00
lastmod: 2025-12-11T11:30:03+06:00
claude: true
reviewed: true
questions:
  starter:
    - "What is a document, and how is a collection of documents different from a table of rows?"
    - "What is BSON, and why does MongoDB store data in it instead of plain JSON?"
    - "What is the _id field, and where does its default value come from?"
    - "What does it mean that MongoDB is schemaless, and what can go wrong because of it?"
    - "When does a database or a collection actually get created in MongoDB?"
  intermediate:
    - "When should related data be embedded in one document, and when should it live in a separate collection?"
    - "How does an index change the way a query finds documents, and what does a collection scan cost?"
    - "Why does the order of fields in a compound index matter?"
    - "What does the aggregation pipeline do, and how is a stage-by-stage pipeline different from a single SQL query?"
    - "What is the difference between a write concern and a read concern?"
  professional:
    - "How does a replica set elect a new primary, and what happens to writes during the election?"
    - "What makes a good shard key, and what happens when a bad one is chosen?"
    - "How do multi-document transactions work in MongoDB, and why are they costlier than single-document writes?"
    - "Why is a single-document update atomic, and how does that shape data modelling?"
    - "What does schema validation add, and how would you change a document shape that millions of documents already use?"
showToc: true
TocOpen: false
draft: false
tags: ["mongodb", "linux"]
---

`mongosh` is the MongoDB shell. It is a JavaScript shell: everything you type is JavaScript, and queries are method calls on `db`. If you know the [psql page]({{< relref "psql.md" >}}), most ideas carry over with different words.

| Postgres | MongoDB |
|---|---|
| database | database |
| table | collection |
| row | document |
| column | field |
| primary key | `_id` |
| JOIN | `$lookup`, or keeping related data in one document |

## Connect

```bash
mongosh                                                    # localhost:27017
mongosh "mongodb://myuser@localhost:27017/mydb?authSource=admin"
mongosh "mongodb+srv://cluster0.example.mongodb.net/mydb" --username myuser   # Atlas
docker exec -it mongo mongosh -u root                      # MongoDB running in a container named mongo
```

Leave the password out of the URL and `mongosh` asks for it, so it doesn't end up in your shell history. `authSource` is the database where the user was created, often `admin`.

Inside, `db.getName()` tells you which database you are using.

## Find your way around

| Command | Does |
|---|---|
| `show dbs` | list databases |
| `use mydb` | switch to a database |
| `show collections` | list collections |
| `db.orders.findOne()` | one document, to see its shape |
| `db.orders.getIndexes()` | indexes on a collection |
| `show users` | users of the current database |
| `help`, `db.orders.help()` | what you can call |
| `exit` | quit |

Collections have no fixed columns, so `findOne()` *(or a few random documents with `db.orders.aggregate([{ $sample: { size: 3 } }])`)* is how you learn what the data looks like.

## Look at the data

```js
db.orders.find().limit(10)
db.orders.find({ status: "paid" })
db.orders.find({ total: { $gt: 50 } })                   // $gt $gte $lt $lte $ne
db.orders.find({ status: { $in: ["paid", "shipped"] } })
db.orders.find({ "customer.city": "Dhaka" })             // a field inside a field
db.orders.find({ email: /@gmail\.com$/ })                // regex
db.orders.find({ couponCode: { $exists: true } })
db.orders.find({}, { email: 1, total: 1, _id: 0 })       // only these fields
db.orders.find().sort({ createdAt: -1 }).limit(5)        // newest 5
```

`find()` shows the first 20 results; type `it` for the next batch.

## Count and group

```js
db.orders.countDocuments({ status: "paid" })
db.orders.estimatedDocumentCount()           // fast, from metadata, whole collection only
db.orders.distinct("status")

db.orders.aggregate([
  { $match: { status: "paid" } },
  { $group: { _id: "$customerId", spent: { $sum: "$total" }, orders: { $sum: 1 } } },
  { $sort: { spent: -1 } },
  { $limit: 5 }
])
```

An aggregation is a list of stages; each stage passes its output to the next.

## Sizes

```js
db.stats(1024 * 1024)            // the current database, sizes in MB
db.orders.dataSize()             // bytes of documents
db.orders.totalIndexSize()       // bytes of indexes
db.orders.totalSize()            // both, as stored on disk
```

## Why is this query slow?

```js
db.orders.find({ status: "paid" }).explain("executionStats")
```

Look at:

- `COLLSCAN`: every document was read. `IXSCAN`: an index was used.
- `totalDocsExamined` against `nReturned`: examining 500,000 documents to return 12 means an index is missing.

```js
db.orders.createIndex({ status: 1, createdAt: -1 })
```

Building an index on a big collection takes time and resources, so plan it on production.

## What is running right now?

```js
db.currentOp({ active: true, secs_running: { $gt: 5 } })   // operations running longer than 5 s
db.killOp(12345)                                            // stop one by its opid
db.serverStatus().connections
db.version()
rs.status()                                                 // replica set members and their health
```

`currentOp` and `killOp` need admin rights.

## Look without touching

`mongosh` has no read-only switch. On production, connect as a user that only has the `read` role; any write then fails instead of happening.

## From scripts

```bash
mongosh "mongodb://localhost:27017/mydb" --quiet --eval 'db.orders.countDocuments()'
mongosh "mongodb://localhost:27017/mydb" report.js        # run a file
```

Export and back up with MongoDB Database Tools, a separate install *(from MongoDB's download page or their apt repository)*:

```bash
mongoexport --uri="mongodb://localhost:27017/mydb" --collection=orders \
  --query='{"status": "paid"}' --out=paid.json
mongoexport --uri="mongodb://localhost:27017/mydb" --collection=orders \
  --type=csv --fields=_id,email,total --out=orders.csv
mongodump --uri="mongodb://localhost:27017/mydb" --out=backup/     # full backup
mongorestore --uri="mongodb://localhost:27017" backup/
```
