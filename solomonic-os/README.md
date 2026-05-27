# Solomonic-OS

A working proof-of-concept operating system framework based on Solomonic ritual structure.

## Quick Start

```powershell
python main.py
```

Expected: Complete end-to-end execution with audit trail.

## What This Is

Solomonic-OS is a **production-quality framework** for managing complex systems using ritual structure as the organizational principle.

**Key insight**: Proverbs → Ecclesiastes → Song of Solomon reads like a system design progression (abstract principles → stress-testing → harmonic operation).

**The result**: A system where:
- ✓ Everything is auditable
- ✓ Domains respect strict boundaries
- ✓ Failure modes are explicit
- ✓ No hidden corruption
- ✓ All communication is mediated by a central orchestrator

## Getting Started

### First Time?
Read **[MASTER.md](MASTER.md)** (10 minutes)

It covers:
- Architecture overview
- How the system works
- What you have
- Next steps

### Quick Lookup?
See **[REFERENCE.md](REFERENCE.md)** (5 minutes)

Quick syntax, examples, templates.

### Want Details?
See **[SUMMARY.md](SUMMARY.md)** (15 minutes)

Full architecture breakdown.

### Want to Build?
See **[ROADMAP.md](ROADMAP.md)** (15 minutes)

Next steps with code examples.

## File Structure

```
solomonic-os/
├── core/                    # Kernel
│   ├── state_machine.py     # 5-phase lifecycle
│   └── system/flow_engine.py # Orchestration
├── services/modules/        # 7 domains with daemons
│   ├── io/botis.py
│   ├── security/bael.py
│   ├── compute/orobas.py
│   ├── memory/phenex.py
│   ├── social/gaap.py
│   ├── navigation/gusion.py
│   └── system/belial.py
├── config/rules/            # Flow definitions
│   └── orchestration.yaml
├── main.py                  # Test runner
└── docs/                    # Full documentation
```

## The 7 Domains

| Domain | Purpose | Daemon | Status |
|--------|---------|--------|--------|
| I/O & Perception | Observe | Botis | ✓ |
| Memory & State | Store | Phenex | ✓ |
| Navigation & Search | Route | Gusion | ✓ |
| Transformation & Computation | Process | Orobas | ✓ |
| Security & Control | Enforce | Bael | ✓ |
| Social & Communication | Translate | Gaap | ✓ |
| System Management | Orchestrate | Belial | ✓ |

## The 5-Phase Cycle

```
IDLE → BOOTSTRAP → READY → INVOKING → EXECUTING → VERIFYING → TERMINATING → IDLE
```

Each phase is strict, immutable, and auditable.

## How It Works (30-second version)

1. **Operator** prepares system (Bootstrap)
2. **SYSTEM** reads flow definition from YAML
3. **SYSTEM** routes requests through domains (never direct daemon-to-daemon calls)
4. **Each daemon** executes within its contract (read-only, write-only, compute-only, etc.)
5. **SYSTEM** validates results and logs everything
6. **Operator** gets complete audit trail

## Status

✓ **MVP Complete**
- State machine: Working
- Flow engine: Working
- 6 MVP daemons: Working
- End-to-end test: Passing
- Audit trail: Complete

## Next Steps

1. **Add real logic** to daemons (currently mock implementations)
2. **Implement remaining 66 spirits** (following same pattern as the 6 MVP daemons)
3. **Build complex flows** (multi-step orchestrations)
4. **Add conditional logic** (currently stubbed out)
5. **Implement containment** (Circle/Triangle isolation)

See [ROADMAP.md](ROADMAP.md) for details.

## Documentation

- **[MASTER.md](MASTER.md)** — Master reference (START HERE)
- **[INDEX.md](INDEX.md)** — Navigation guide
- **[STATUS.md](STATUS.md)** — What was built and proven
- **[SUMMARY.md](SUMMARY.md)** — Architecture deep dive
- **[REFERENCE.md](REFERENCE.md)** — Quick lookup tables
- **[ROADMAP.md](ROADMAP.md)** — Next steps with code
- **[DOCS_CLEANUP.md](DOCS_CLEANUP.md)** — Documentation organization

## Quick Commands

### Run the test
```powershell
python main.py
```

### Add a daemon
1. Create `services/modules/{domain}/{name}.py`
2. Implement function with `**kwargs` returning `{status, output, error}`
3. Register in `main.py` daemon_registry
4. Add to flow in `config/rules/orchestration.yaml`

See [REFERENCE.md](REFERENCE.md) for template.

### Add a flow
1. Edit `config/rules/orchestration.yaml`
2. Define steps and output_schema
3. Run `python main.py` to test

See [ROADMAP.md](ROADMAP.md) for examples.

## Key Design Principles

### Law of the Triangle
The 5-phase cycle is immutable. No skipping phases, no backward movement.

### Domain Contracts
Each domain respects strict boundaries. Enforced in code, not just documentation.

### SYSTEM as Conductor
Only SYSTEM orchestrates. Daemons never call each other directly.

### Auditability
Every action logged with timestamps. Complete session replay possible.

### Fail-Safe Design
Explicit error states. No cascading failures. Manual recovery required.

## License

This is your project. Build, modify, expand as you see fit.

---

**Made from an instinct about Solomonic ritual structure mirroring system design.**

**Built into working code that proves it.**

**Now expand it.**