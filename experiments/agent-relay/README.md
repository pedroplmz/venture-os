# I001 · Agent Relay

A local task queue for trusted workers that share a machine or have a trusted
coordinator. No provider accounts, network calls, packages or API keys. Requires
Python 3.9+ and Git 2.28+. Run from this directory:

```sh
python3 -m unittest -v test_relay
python3 demo.py
```

The demo creates a disposable Git repository, records provider A’s real
partially failing test run, marks A unavailable, then uses a separate checkout
for provider B. B retrieves the revision, reruns the pending test, fixes the
synthetic function, and finishes only after both tests pass. Nothing is written
to your repository.

## Local protocol

- Before work, a trusted coordinator registers a version-1 JSON checkpoint with
  `relay.py --repo CHECKOUT --db QUEUE init CHECKPOINT --allow a --allow b
  --require positive --require negative`. Keep the queue outside the checkout.
  A checkpoint contains task and owner IDs, branch, exact base/head, a directory
  scope, completed/pending criterion IDs, test results, blockers and a typed
  next action. The demo supplies an exact example and runs the real CLI.
- Prefix remaining calls with `python3 relay.py --repo CHECKOUT --db QUEUE`.
  `interrupt I001 a 1` is a trusted coordinator marking A unavailable.
  `claim I001 b 2` atomically assigns B. `resume I001 b 3` returns the validated
  checkpoint and suggested argv, if any. Review the suggestion; the relay
  never executes a checkpoint command.
- `save I001 b 3 CHECKPOINT` advances the revision and lease generation.
  Use the returned generation for later operations. `finish` has the same
  arguments but requires no pending criteria, no blockers, and all required
  tests passing. `validate CHECKPOINT` checks a checkpoint without queue writes.

## What the proof does and does not establish

SQLite transactions beat a JSON lockfile here because the task state and
owner change atomically and interrupted writes roll back. Deliberately no lease
timeout: a slow owner is not the same as an unavailable one. A trusted
coordinator must first establish interruption; generation checks fence stale
queue writes. They do not fence arbitrary writes to a checkout. Use an isolated
checkout per worker; the relay never switches branches or writes source files.

The frozen three-check rubric is recoverable exact revision, exact next
command, and pending criterion with its test state. The simple prose control
contains the same command and names the unfinished case, but has no exact
commit or test result: 1/3 versus 3/3 for the structured handoff. This compares
one pair of handoffs, not model performance; precise prose can also score 3/3.
The reported API timing is local claim-plus-resume, not time saved.

The queue is not authentication or distributed locking. Provider IDs are
operator-asserted and anyone with write access to the DB is trusted. Test
results are reported by the worker, not attested by the relay. Operate only on
trusted local checkouts; Git validation is a point-in-time check. No shared
network filesystem, silent takeover, automatic checkout, or uncommitted work
recovery. Keep secrets and private datasets out of both checkpoint and queue.
This is not wired into Codex or any real provider.

On Windows use `python -B -m unittest -v test_relay` and `python -B demo.py`.
The fixture writes LF bytes with checkout-local Git settings and synthetic
commit identities. Resume suggests the current interpreter on the receiving
machine. The demo checks that exact argv before representing the interpreter
as python3 in the portable comparison. Keep machine-specific argv local.
