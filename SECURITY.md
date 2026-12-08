# Security policy

## Supported versions

Sieve is pre-1.0. Security fixes land on the latest release and on `main`.

## Reporting a vulnerability

Do not open a public issue for a security problem. Use GitHub's private
vulnerability reporting on this repository, or email the maintainer at the
address on the GitHub profile. Include the version, the operating system, a
reproduction, and the impact. You will get an acknowledgement within 72 hours.

## What Sieve stores

Sieve keeps compressed originals under `~/.sieve` (or `SIEVE_CACHE_DIR`) so
the agent can recover exact bytes. Tool output can contain secrets. The default
build redacts common secret patterns before storing, keeps originals for seven
days, and caps the store at 512 MiB. Treat the store as sensitive local data.

- The daemon and proxy bind to loopback only.
- There is no telemetry and no network call to Sieve servers.
- The store is readable by the local user. Use full-disk encryption on shared
  machines.
- Set `SIEVE_CACHE_DIR` to a directory with restrictive permissions if the
  default location is not appropriate.
- Set `SIEVE_RETENTION_DAYS` (default 7) and `SIEVE_STORE_MAX_BYTES` (default
  512 MiB). Run `sieve clean` to prune immediately, or `sieve clean --all` to
  delete every stored original.

## Scope

In scope: path traversal, command injection, secret leakage, unsafe
deserialization, denial of service through crafted tool output, and proxy
request smuggling.

Out of scope: vulnerabilities in the coding agent, the model provider, or the
user's own shell commands; denial of service caused by giving Sieve a
multi-gigabyte input beyond the documented limit.
