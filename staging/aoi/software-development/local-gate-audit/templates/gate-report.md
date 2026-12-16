# Gate Audit — <repo> (<worktree>)

- Measured (UTC/local): <start>–<end>
- Runner/tools: <runner>, <Rust/Python/tool versions>
- Repo: <path>
- HEAD: <sha> — <subject>
- Worktree: <clean | N modified, M untracked>; baseline log: <path>
- Env isolation: <PYTHONPATH/PYTHONHOME handling; PATH notes>
- Official run: <log dir/summary>; diagnostics: <reruns/ paths>

## Summary

One row per gate. Status: PASS / FAIL / TIMEOUT / OBSOLETE / BLOCKED.

| # | Gate | Command | Time | Exit | Status | Main issue |
|---|---|---|---|---|---|---|
| 1 | <gate> | <command> | <ms/s> | <code> | <status> | <one line> |

## Findings

### Gate <n> — <name> — <status>

- Command/log: <...>
- Stage/exit: <compile/link/test/doc/env>; exit <code>
- Evidence: <file:line> — <exact error>
- Classification: <obsolete command | environment/PATH | stale artifact | lock | real source | dependency/license>
- Rerun: <command, time, result> or "none"
- Action: <what must happen next; who>

(repeat per red gate)

## Bottlenecks / slow points

- <gate>: <time>, dominated by <compile/link/test>; <why>.
- <serial dependency / lock / cache effect>.

## Reruns & diagnostics

| Purpose | Command/log | Result |
|---|---|---|
| <official vs diagnostic> | <...> | <...> |

## Not run / caveats

- <gate>: <why>; <what would be needed>.

## Preliminary optimization suggestions

1. <...>
2. <...>

## Conclusion

- <one paragraph: what is real, what was invalid, what to do next>.
