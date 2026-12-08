// Sieve plugin for OpenCode.
// Compresses noisy shell output after the tool returns, keeps the original in
// ~/.sieve, and tells the agent how to recover it. Fails open: any error means
// the original output reaches the model unchanged.
import {
  appendFileSync, closeSync, mkdirSync, openSync, statSync, unlinkSync, writeFileSync,
} from "node:fs"
import { spawn } from "node:child_process"
import { homedir } from "node:os"
import { join } from "node:path"

const DAEMON_URL = process.env.SIEVE_DAEMON_URL || "http://127.0.0.1:43117"
const BUDGET = clamp(Number(process.env.SIEVE_BUDGET) || 800, 100, 4000)
const MIN_TOKENS = clamp(Number(process.env.SIEVE_MIN_TOKENS) || 1000, 200, 50000)
const MIN_SAVED_PCT = clamp(Number(process.env.SIEVE_MIN_SAVED_PCT) || 20, 0, 95)
const START_TIMEOUT_MS = clamp(
  Number(process.env.SIEVE_DAEMON_START_TIMEOUT_MS) || 10000, 1000, 60000)
const TOOLS = new Set((process.env.SIEVE_TOOLS || "shell,bash").split(","))
const SKIP_COMMAND = [
  /^\s*sieve\b/i,
  /^\s*opencode\b/i,
  /\bgit\s+(diff|show|log\s+-p)\b/i,
]
const SKIP_TEXT = /(^|\n)diff --git |(^|\n)--- a\/|(^|\n)\+\+\+ b\//

const state = { starting: null, downUntil: 0 }

function clamp(value, low, high) {
  return Math.min(high, Math.max(low, value))
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

function cacheDir() {
  return join(homedir(), ".sieve")
}

function log(line) {
  try {
    mkdirSync(cacheDir(), { recursive: true })
    appendFileSync(join(cacheDir(), "plugin.log"),
      new Date().toISOString() + " " + line + "\n")
  } catch {
    // Logging must never break a tool call.
  }
}

function estimateTokens(text) {
  return Math.ceil(text.length / 4)
}

function textOf(result) {
  if (!result) return null
  const content = result.content
  if (typeof content === "string") return content
  if (Array.isArray(content)) {
    if (content.some((part) => part && part.type !== "text")) return null
    return content.map((part) => part.text || "").join("")
  }
  if (typeof result.output === "string") return result.output
  return null
}

function withText(result, text) {
  const next = { ...result }
  if (Array.isArray(result.content)) {
    next.content = [{ type: "text", text }]
  } else if (typeof result.content === "string") {
    next.content = text
  }
  if (typeof result.output === "string") next.output = text
  return next
}

function commandOf(input) {
  if (!input || typeof input !== "object") return ""
  return typeof input.command === "string" ? input.command : ""
}

async function ping() {
  try {
    const response = await fetch(DAEMON_URL + "/health", {
      signal: AbortSignal.timeout(500),
    })
    if (!response.ok) return false
    const body = await response.json()
    return body.app === "sieve"
  } catch {
    return false
  }
}

function startLockPath() {
  return join(cacheDir(), "daemon.starting")
}

function acquireStartLock() {
  const path = startLockPath()
  try {
    mkdirSync(cacheDir(), { recursive: true })
    const fd = openSync(path, "wx")
    writeFileSync(fd, String(process.pid))
    closeSync(fd)
    return true
  } catch {
    try {
      if (Date.now() - statSync(path).mtimeMs > 15000) {
        unlinkSync(path)
        return acquireStartLock()
      }
    } catch {
      // The lock disappeared or cannot be inspected; let the caller try.
    }
    return false
  }
}

function releaseStartLock() {
  try {
    unlinkSync(startLockPath())
  } catch {
    // Another process may have removed a stale lock.
  }
}

function daemonLogFd() {
  try {
    mkdirSync(cacheDir(), { recursive: true })
    return openSync(join(cacheDir(), "daemon.log"), "a")
  } catch {
    return "ignore"
  }
}

function candidates(port) {
  const list = []
  if (process.env.SIEVE_BIN) {
    list.push({ cmd: process.env.SIEVE_BIN, args: ["serve", "--port", port] })
  }
  list.push({ cmd: "sieve", args: ["serve", "--port", port] })
  list.push({
    cmd: process.env.SIEVE_PYTHON || "python",
    args: ["-m", "sieve", "serve", "--port", port],
  })
  if (process.platform === "win32") {
    list.push({ cmd: "py", args: ["-3", "-m", "sieve", "serve", "--port", port] })
  }
  return list
}

async function spawnCandidate(candidate) {
  return await new Promise((resolve) => {
    let settled = false
    const fd = daemonLogFd()
    let child
    try {
      child = spawn(candidate.cmd, candidate.args, {
        detached: true,
        stdio: ["ignore", fd, fd],
        windowsHide: true,
      })
    } catch (error) {
      log("spawn " + candidate.cmd + " failed: " + error.message)
      if (typeof fd === "number") {
        try { closeSync(fd) } catch { /* ignore */ }
      }
      resolve(false)
      return
    }
    const done = (ok) => {
      if (settled) return
      settled = true
      if (typeof fd === "number") {
        try { closeSync(fd) } catch { /* ignore */ }
      }
      resolve(ok)
    }
    child.once("error", (error) => {
      log("spawn " + candidate.cmd + " failed: " + error.message)
      done(false)
    })
    child.once("spawn", () => done(true))
    setTimeout(() => done(true), 500)
    child.unref()
  })
}

async function waitForHealth(timeoutMs) {
  const deadline = Date.now() + timeoutMs
  while (Date.now() < deadline) {
    if (await ping()) return true
    await sleep(250)
  }
  return false
}

async function startDaemon() {
  if (Date.now() < state.downUntil) return false
  const port = new URL(DAEMON_URL).port || "43117"
  if (await ping()) return true
  if (!acquireStartLock()) {
    // Another OpenCode session is already starting the daemon. Wait for it.
    return await waitForHealth(START_TIMEOUT_MS)
  }
  try {
    for (const candidate of candidates(port)) {
      if (await ping()) return true
      if (!(await spawnCandidate(candidate))) continue
      if (await waitForHealth(START_TIMEOUT_MS)) return true
    }
    state.downUntil = Date.now() + 30000
    log("daemon did not answer on " + DAEMON_URL)
    return false
  } finally {
    releaseStartLock()
  }
}

async function ensureDaemon() {
  if (await ping()) return true
  if (!state.starting) {
    state.starting = startDaemon().finally(() => {
      state.starting = null
    })
  }
  return state.starting
}

async function compress(text) {
  if (!(await ensureDaemon())) return null
  try {
    const response = await fetch(DAEMON_URL + "/compress", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ text, budget: BUDGET }),
      signal: AbortSignal.timeout(5000),
    })
    if (!response.ok) {
      log("compress http " + response.status)
      return null
    }
    return await response.json()
  } catch (error) {
    log("compress failed: " + error.message)
    return null
  }
}

export default {
  id: "sieve",
  async setup(ctx) {
    if (process.env.SIEVE_DEBUG) {
      log("plugin loaded, daemon " + DAEMON_URL + ", budget " + BUDGET)
    }
    await ctx.tool.hook("execute.after", async (event) => {
      try {
        if (event.status !== "completed") return
        if (!TOOLS.has(event.tool)) return
        const original = textOf(event.result)
        if (!original || estimateTokens(original) < MIN_TOKENS) return
        if (original.includes("[sieve] ") && original.includes("sieve original ")) return
        const command = commandOf(event.input)
        if (SKIP_COMMAND.some((pattern) => pattern.test(command))) return
        if (SKIP_TEXT.test(original.slice(0, 4000))) return
        const result = await compress(original)
        if (!result || !result.changed || !result.ref) return
        if (result.saved_pct < MIN_SAVED_PCT) return
        if (result.tokens_before - result.tokens_after < 100) return
        const lines = original.split(/\r?\n/).length
        const kept = result.text.split("\n").length
        const footer = "\n\n[sieve] " + result.tokens_before + " -> " + result.tokens_after +
          " tokens (" + result.saved_pct + "% saved), " + lines + " -> " + kept +
          " lines. Recover: sieve original " + result.ref +
          " (--start N --end M, 1-based)"
        event.result = withText(event.result, result.text + footer)
      } catch (error) {
        log("hook failed: " + error.message)
      }
    })
  },
}
