# Solomonic-OS Implementation Roadmap

## Current State

✓ **Foundation Complete**
- State machine: working
- Flow engine: working
- First daemon (Botis): working
- Orchestration YAML: defined
- Test infrastructure: working

❌ **Flow Blocked**
- Need 6 more daemons to complete MVT
- Current test fails because Security daemon (Bael) doesn't exist

---

## Phase 1: Complete the MVP (6 Daemons) — 30-60 minutes

### 1. Bael (Security)
**File**: `services/modules/security/bael.py`

```python
# Skeleton
def check_permission(subject, action, resource, token, context):
    # MVP: always allow
    return {
        'status': 'success',
        'output': {
            'decision': 'allow',
            'reason': 'mvp_default',
            'required_token': None
        },
        'error': None
    }
```

### 2. Orobas (Compute)
**File**: `services/modules/compute/orobas.py`

```python
# Skeleton
def transform(input_data, transform_spec, constraints):
    # MVP: identity transform (pass through)
    return {
        'status': 'success',
        'output': {
            'output_data': input_data,
            'integrity_report': 'ok'
        },
        'error': None
    }
```

### 3. Phenex (Memory)
**File**: `services/modules/memory/phenex.py`

```python
# Skeleton
def structure(raw_data, schema_id, key, context):
    # MVP: accept and mock-store
    return {
        'status': 'success',
        'output': {
            'structured_data': raw_data,
            'write_result': 'success'
        },
        'error': None
    }
```

### 4. Belial (System)
**File**: `services/modules/system/belial.py`

```python
# Skeleton
def validate_and_return(flow_id, results, trace):
    # MVP: pass through
    return {
        'status': 'success',
        'output': {
            'flow_result': results,
            'trace': trace
        },
        'error': None
    }
```

### 5. Gaap (Social)
**File**: `services/modules/social/gaap.py`

```python
# Skeleton
def translate(source_representation, target_format, context):
    # MVP: identity translation
    return {
        'status': 'success',
        'output': {
            'translated_representation': source_representation,
            'mapping_info': {}
        },
        'error': None
    }
```

### 6. Gusion (Navigation)
**File**: `services/modules/navigation/gusion.py`

```python
# Skeleton
def select_path(options, criteria, context):
    # MVP: select first option
    return {
        'status': 'success',
        'output': {
            'selected_option': options[0] if options else None,
            'rationale': 'mvp_default'
        },
        'error': None
    }
```

---

## Phase 2: Validate End-to-End Flow — 15 minutes

1. Register all 6 daemons in `main.py` daemon_registry
2. Run the MVT: `python3 main.py`
3. Flow should complete successfully: `io.inspect_and_structure` → READY → IDLE

**Expected output**: 
- All 5 steps execute successfully
- Final result validates against output_schema
- Complete execution trace logs all steps

---

## Phase 3: Implement Real Daemon Logic (Optional but Recommended)

Once the flow works, flesh out each daemon:

### Bael (Security) - Real Version
- Load policies from `config/policies/`
- Validate operator tokens (via Authority module)
- Check capability lists
- Enforce containment boundaries

### Orobas (Compute) - Real Version
- Implement actual transformation types (identity, type_cast, etc.)
- Validate invariants
- Handle overflow/errors gracefully

### Phenex (Memory) - Real Version
- Implement schema validation
- Create versioned schema migration
- Write-ahead logging for transactions
- Rollback capability

### Belial (System) - Real Version
- Implement orchestration rule engine
- Add scheduler for timed invocations
- Implement supervisor for daemon health checks
- Add watchdog timers

### Gaap (Social) - Real Version
- Implement data format conversions (JSON ↔ YAML, etc.)
- Handle lossy translations with warnings
- Support custom mapping rules

### Gusion (Navigation) - Real Version
- Implement pathfinding with cost functions
- Support multiple criteria (Pareto optimization)
- Cache "last known good" routes

---

## Phase 4: Expand to Full 72 Spirits (After MVP Works)

Once you have the 6 core daemons working:

1. **Group by domain** (you already have the taxonomy)
   - I/O & Perception: Vassago, Marbas, Buer, Botis (done), Foras, Orias, Astaroth, Paimon
   - Memory & State: Phenex (done), Bifrons, Allocer, Agares, Furcas, Glasya-Labolas, Dantalion
   - etc.

2. **Implement 1-2 per domain** (pattern is established)
   - Copy Botis/Phenex template
   - Fill in domain-specific logic
   - Add to registry
   - Add flows in orchestration.yaml

3. **Build composite flows**
   - Chains of 3+ daemons
   - Complex conditional logic
   - Error recovery paths

---

## Quick Reference: Adding a New Daemon

```bash
# 1. Create the daemon file
touch services/modules/{domain}/{daemon_name}.py

# 2. Implement the class
# Copy Botis/Phenex template and adapt

# 3. Register in main.py
# daemon_registry['{domain}.{daemon_name}.{method}'] = module.method

# 4. Add flows in orchestration.yaml
# Create new flows that call the daemon

# 5. Test
# python3 main.py
```

---

## Files to Create Next

```
services/modules/
├── io/
│   ├── botis.py                    ✓ (done)
│   ├── vassago.py
│   ├── marbas.py
│   └── ...
├── memory/
│   ├── phenex.py                   (TODO - see above)
│   ├── bifrons.py
│   └── ...
├── navigation/
│   ├── gusion.py                   (TODO - see above)
│   └── ...
├── compute/
│   ├── orobas.py                   (TODO - see above)
│   └── ...
├── security/
│   ├── bael.py                     (TODO - see above)
│   └── ...
├── social/
│   ├── gaap.py                     (TODO - see above)
│   └── ...
└── system/
    ├── belial.py                   (TODO - see above)
    └── ...
```

---

## Definition of "Done" for MVP

✓ State machine complete
✓ Flow engine working
✓ 6 daemons implemented (even if mock)
✓ End-to-end flow executes successfully
✓ All steps log correctly
✓ Output validates against schema
✓ No domain contracts violated

**Estimated time to "Done"**: 1-2 hours total (you already have the hard part done)

---

## Key Insight

You've done the **architecture work** (the hard part). The daemons are mostly **formulaic implementation** (the easy part). Each new daemon is just:

1. Receive inputs per contract
2. Do domain-specific logic
3. Return standard envelope
4. Register and wire up

That's why the folder structure and contracts matter so much—they make the rest of the work mechanical.

---

## Next Session

When you come back to work on this:

1. Implement the 6 daemon skeletons (copy-paste from above)
2. Run `python3 main.py` and verify end-to-end
3. Expand to more spirits once that works
4. Build complex flows

You're not starting from zero. The foundation is solid. It's just finishing the implementation.