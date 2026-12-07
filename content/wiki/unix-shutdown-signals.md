---
title: "UNIX shutdown signals (and handling them in Go)"
date: 2025-11-11T11:30:03+06:00
showToc: true
TocOpen: false
draft: false
tags: ["go", "linux"]
---

I had a task: *"when the user presses `Ctrl+C` in the terminal, the application should shut down gracefully."* While looking for the best way to do it, I learned about signals. A signal is a small notification that the operating system *(or another process)* sends to a program to tell it that something happened.

There are many signals. These are the ones related to stopping a program:

- **SIGTERM**: the polite "please stop" signal. It is what `kill <pid>` sends by default, and what `systemctl stop` and `docker stop` send first. A program can catch it and clean up.
- **SIGINT**: sent when the user presses `Ctrl+C` in the terminal. It can also be caught.
- **SIGQUIT**: sent when the user presses `Ctrl+\`. By default it stops the program and may write a core dump. A Go program instead prints every goroutine's stack trace and exits.
- **SIGKILL**: stops the program immediately. It **cannot be caught or ignored**, so there is no chance to clean up. Tools like `systemctl` and `docker stop` send it only when a program hasn't exited some seconds after SIGTERM.

`Ctrl+D` is not a signal. It sends "end of input" *(EOF)* to a program reading from the terminal.

So **SIGINT** and **SIGTERM** are the two to handle: one covers the user pressing `Ctrl+C`, the other covers service managers and containers.

## Handling them in Go

In Go's standard library, the `os/signal` package receives operating system signals. `signal.Notify` delivers them on a channel of type `os.Signal`, and a channel is a natural fit because receiving from it blocks until a signal arrives.

```go
package main

import (
	"fmt"
	"os"
	"os/signal"
	"syscall"
)

func main() {
	// start the real work here, e.g. go server.ListenAndServe()

	shutdown := make(chan os.Signal, 1)
	signal.Notify(shutdown, os.Interrupt, syscall.SIGTERM)

	sig := <-shutdown // blocks until Ctrl+C or SIGTERM
	fmt.Println("shutting down:", sig)

	// clean up here: close connections, flush logs, finish in-flight requests
}
```

The channel must be **buffered**. `signal.Notify` never waits for the receiver, so with an unbuffered channel a signal can arrive while nobody is listening and be dropped.

## The modern way: `signal.NotifyContext`

Since Go 1.16, `signal.NotifyContext` gives you a `context.Context` that is cancelled when a signal arrives. That fits naturally with code that already passes contexts around, like HTTP servers and database calls:

```go
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()

<-ctx.Done() // Ctrl+C or SIGTERM lands here
fmt.Println("shutting down")
```

Call `stop()` once shutdown has begun. A second `Ctrl+C` then gets the default behaviour and kills the program straight away, which is handy when a graceful shutdown hangs.
