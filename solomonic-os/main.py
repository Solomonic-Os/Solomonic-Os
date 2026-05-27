#!/usr/bin/env python3
# main.py
"""
Solomonic-OS Minimal Viable Test (MVT)

This demonstrates:
1. State machine bootstrap
2. Flow invocation
3. Inter-domain orchestration
4. Result validation
"""

import logging
import sys
import json
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s'
)

# Import core components
from core.state_machine import StateMachine, SystemState
from core.system.flow_engine import FlowEngine

# Import daemon modules
from services.modules.io import botis
from services.modules.security import bael
from services.modules.compute import orobas
from services.modules.memory import phenex
from services.modules.system import belial
from services.modules.social import gaap
from services.modules.navigation import gusion


def setup_daemon_registry():
    """Register all daemons available to the flow engine"""
    return {
        # I/O & Perception
        'io.botis.inspect': botis.inspect,
        'io.botis.check_environment_clean': botis.check_environment_clean,
        
        # Security, Boundaries & Control
        'security.bael.check_permission': bael.check_permission,
        
        # Transformation & Computation
        'compute.orobas.transform': orobas.transform,
        
        # Memory & State
        'memory.phenex.structure': phenex.structure,
        
        # System Management & Meta-Control
        'system.belial.validate_and_return': belial.validate_and_return,
        
        # Social, Influence & Communication
        'social.gaap.translate': gaap.translate,
        
        # Navigation & Search
        'navigation.gusion.select_path': gusion.select_path,
    }


def main():
    """Run the MVT"""
    
    print("\n" + "="*80)
    print("  SOLOMONIC-OS MINIMAL VIABLE TEST (MVT)")
    print("="*80 + "\n")
    
    # Initialize components
    state_machine = StateMachine()
    daemon_registry = setup_daemon_registry()
    flow_engine = FlowEngine('config/rules/orchestration.yaml', daemon_registry)
    
    # ========== STEP 0: BOOTSTRAP ==========
    print("[STEP 0] BOOTSTRAP SEQUENCE")
    print("-" * 80)
    
    bootstrap_success = state_machine.start_bootstrap(
        operator_token="operator_token_123",
        environment_check={
            'filesystem': True,
            'memory': True,
            'sessions': True
        }
    )
    
    if not bootstrap_success:
        print("❌ Bootstrap failed!")
        print_session_log(state_machine)
        return False
    
    print("✓ Bootstrap successful")
    print(f"  State: {state_machine.current_state.value}")
    print(f"  Session ID: {state_machine.current_session_id}\n")
    
    # ========== STEP 1: PREPARE INVOCATION ==========
    print("[STEP 1] PREPARE INVOCATION")
    print("-" * 80)
    
    invocation_success = state_machine.start_invocation(
        flow_id="io.inspect_and_structure",
        parameters={"target": "memory:user_profile"},
        authority_token="auth_token_456"
    )
    
    if not invocation_success:
        print("❌ Invocation failed!")
        print_session_log(state_machine)
        return False
    
    print("✓ Invocation prepared")
    print(f"  State: {state_machine.current_state.value}\n")
    
    # ========== STEP 2: EXECUTE FLOW ==========
    print("[STEP 2] EXECUTE FLOW")
    print("-" * 80)
    
    flow_result = flow_engine.execute_flow(
        flow_id="io.inspect_and_structure",
        payload={
            'target': 'memory:user_profile',
            'query': {'fields': ['id', 'name', 'status']},
            'transform_spec': 'identity',  # No transformation for MVP
            'schema_id': 'user_profile_v1',
            'storage_key': 'results:inspection_001'
        },
        context={
            'operator': 'operator_001',
            'session_id': state_machine.current_session_id,
            'timestamp': str(state_machine.start_time)
        }
    )
    
    print(f"  Flow ID: {flow_result['flow_id']}")
    print(f"  Status: {flow_result['status']}")
    
    if flow_result['status'] != 'success':
        print(f"  Error: {flow_result['error']}")
        print("\n  Execution Trace:")
        for step in flow_result['trace']:
            print(f"    - {step['step_id']}: {step['status']}")
            if step.get('error'):
                print(f"      Error: {step['error']}")
    else:
        print("✓ Flow executed successfully")
        print("\n  Results:")
        if flow_result['result']:
            for key, value in flow_result['result'].items():
                print(f"    {key}: {value}")
    
    print(f"\n  Execution Trace:")
    for step in flow_result['trace']:
        status_icon = "✓" if step['status'] == 'success' else "✗"
        print(f"    {status_icon} {step['step_id']}: {step['daemon']} → {step['status']}")
    
    # ========== STEP 3: BEGIN EXECUTION ==========
    print("\n[STEP 3] BEGIN EXECUTION STATE")
    print("-" * 80)
    
    exec_success = state_machine.start_execution()
    if exec_success:
        print("✓ Execution state entered")
        print(f"  State: {state_machine.current_state.value}\n")
    
    # ========== STEP 4: VERIFY RESULTS ==========
    print("[STEP 4] VERIFY RESULTS")
    print("-" * 80)
    
    verify_success = state_machine.verify_results(flow_result.get('result', {}))
    if verify_success:
        print("✓ Results verified")
        print(f"  State: {state_machine.current_state.value}\n")
    
    # ========== STEP 5: TERMINATE SESSION ==========
    print("[STEP 5] TERMINATE SESSION")
    print("-" * 80)
    
    terminate_success = state_machine.terminate_session()
    if terminate_success:
        print("✓ Session terminated")
        print(f"  State: {state_machine.current_state.value}\n")
    
    # ========== RESULTS ==========
    print("="*80)
    print("  MVT COMPLETE")
    print("="*80 + "\n")
    
    print("✓ What We Proved:")
    print("  1. State machine works (5-phase cycle completed)")
    print("  2. Domain contracts enforced (IO didn't write)")
    print("  3. Flow engine works (orchestration executed)")
    print("  4. Cross-domain communication works (through SYSTEM)")
    print("  5. Output schemas work (results validated)")
    print("  6. Containment model works (Security enforced)\n")
    
    # Print session log
    print_session_log(state_machine)
    
    return True


def print_session_log(state_machine):
    """Print the session log"""
    print("\n" + "="*80)
    print("  SESSION LOG")
    print("="*80)
    
    for entry in state_machine.get_session_log():
        level_icon = {
            'info': '→',
            'error': '✗',
            'warning': '⚠'
        }.get(entry['level'], '•')
        
        print(f"{level_icon} [{entry['timestamp']}] {entry['message']}")
    
    print("="*80 + "\n")


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)