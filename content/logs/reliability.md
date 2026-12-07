---
title: "reliability"
date: 2026-12-07
description: "A system is reliable when it keeps working correctly even when things go wrong."
terms: ["reliable"]
sources:
  - "*Designing Data-Intensive Applications*: Reliable, Scalable, and Maintainable Applications"
aliases: ["/interns/reliability/"]
---

A system is **reliable** when it keeps doing what its users expect *(the right results, at an acceptable speed, without letting the wrong people in)*, even when parts of it go wrong.

**Fault vs failure.** A *fault* is one component going wrong: a disk dies, a process crashes. A *failure* is when the whole system stops serving its users. You can't remove every fault, so the goal is to be **fault-tolerant**: stop faults from turning into failures.

Where faults come from:

- **Hardware:** disks wear out, RAM goes bad, power cuts, someone unplugs the wrong cable. The usual answer is redundancy: spare disks, extra machines.
- **Software:** bugs, a process that eats all the memory, a slow dependency that causes everything behind it to back up. These are dangerous because they often hit every machine at once.
- **Humans:** a bad config push or a wrong command. Make mistakes hard to make, easy to undo *(rollbacks)*, and quick to notice *(monitoring)*.

Reliability isn't free, and sometimes it's fine to trade some of it away *(a prototype, a hobby project)*. Just know you're doing it.
