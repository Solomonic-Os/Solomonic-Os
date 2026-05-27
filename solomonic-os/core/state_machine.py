# core/state_machine.py
"""
Solomonic-OS State Machine

The kernel lifecycle controller. Enforces strict state transitions and prevents deviation.
This is the heart of the "Law of the Triangle" - no phase can be skipped, no backward movement.
"""

from enum import Enum
from datetime import datetime
from typing import Dict, Any, Optional
import logging
import uuid

logger = logging.getLogger(__name__)


class SystemState(Enum):
    """System states - strictly ordered, no backward movement"""
    IDLE = "idle"                    # System is off / between sessions
    BOOTSTRAP = "bootstrap"          # Preparation phase (most critical)
    READY = "ready"                  # Successfully initialized, awaiting invocation
    INVOKING = "invoking"            # In the process of calling a flow
    EXECUTING = "executing"          # Flow is running
    VERIFYING = "verifying"          # Checking results / compliance
    TERMINATING = "terminating"      # License to depart + cleanup
    ERROR = "error"                  # Failed state - requires manual reset


class StateMachine:
    """
    Solomonic-OS State Machine
    
    Enforces strict, immutable state transitions.
    No phase can be skipped.
    No backward movement.
    All transitions are logged and auditable.
    """
    
    def __init__(self):
        self.current_state: SystemState = SystemState.IDLE
        self.session_log: list = []
        self.current_session_id: Optional[str] = None
        self.start_time: Optional[datetime] = None
        self.active_capabilities: list = []
        
        # Strict transition rules - immutable
        self.valid_transitions = {
            SystemState.IDLE: [SystemState.BOOTSTRAP],
            SystemState.BOOTSTRAP: [SystemState.READY, SystemState.ERROR],
            SystemState.READY: [SystemState.INVOKING, SystemState.ERROR],
            SystemState.INVOKING: [SystemState.EXECUTING, SystemState.ERROR],
            SystemState.EXECUTING: [SystemState.VERIFYING, SystemState.ERROR],
            SystemState.VERIFYING: [SystemState.TERMINATING, SystemState.ERROR],
            SystemState.TERMINATING: [SystemState.IDLE, SystemState.ERROR],
            SystemState.ERROR: [SystemState.IDLE]  # Only manual reset allowed
        }
    
    def log_event(self, message: str, level: str = "info"):
        """Log an event with timestamp and state"""
        timestamp = datetime.now().isoformat()
        entry = {
            'timestamp': timestamp,
            'state': self.current_state.value,
            'message': message,
            'level': level
        }
        self.session_log.append(entry)
        
        if level == "error":
            logger.error(f"[{self.current_state.value}] {message}")
        elif level == "warning":
            logger.warning(f"[{self.current_state.value}] {message}")
        else:
            logger.info(f"[{self.current_state.value}] {message}")
    
    def transition(self, new_state: SystemState, metadata: Dict = None) -> bool:
        """Transition to a new state - only allowed if in valid_transitions"""
        if new_state not in self.valid_transitions.get(self.current_state, []):
            self.log_event(
                f"Invalid transition: {self.current_state.value} → {new_state.value}",
                "error"
            )
            return False
        
        old_state = self.current_state
        self.current_state = new_state
        
        meta_str = f" | Metadata: {metadata}" if metadata else ""
        self.log_event(f"Transition: {old_state.value} → {new_state.value}{meta_str}")
        
        return True
    
    # ===================== PHASE METHODS =====================
    
    def start_bootstrap(self, operator_token: str, environment_check: Dict) -> bool:
        """Phase 1: Secure Bootstrap - prepare system for invocation"""
        if self.current_state != SystemState.IDLE:
            self.log_event("Cannot bootstrap - system not in IDLE state", "error")
            return False
        
        # Generate unique session ID
        self.current_session_id = f"session_{uuid.uuid4().hex[:12]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.start_time = datetime.now()
        
        self.log_event("=== STARTING BOOTSTRAP SEQUENCE ===")
        self.log_event(f"Session ID: {self.current_session_id}")
        self.transition(SystemState.BOOTSTRAP, {"session_id": self.current_session_id})
        
        # Run all preparation checks
        checks = [
            ("operator_authenticated", self._verify_operator_token(operator_token)),
            ("environment_clean", self._validate_environment(environment_check)),
            ("timing_valid", self._check_timing_window()),
            ("tools_ready", self._validate_tools()),
            ("no_prior_state", self._verify_clean_slate())
        ]
        
        failed = [name for name, passed in checks if not passed]
        
        if failed:
            self.log_event(f"Bootstrap failed. Issues: {', '.join(failed)}", "error")
            self.transition(SystemState.ERROR)
            return False
        
        self.transition(SystemState.READY)
        self.log_event("Bootstrap completed successfully. System is READY.")
        return True
    
    def start_invocation(self, flow_id: str, parameters: Dict, authority_token: str) -> bool:
        """Phase 2: Invocation - begin executing a flow"""
        if self.current_state != SystemState.READY:
            self.log_event("Cannot invoke - system not in READY state", "error")
            return False
        
        self.log_event(f"Invocation starting: flow={flow_id}")
        self.transition(SystemState.INVOKING, {"flow_id": flow_id})
        
        return True
    
    def start_execution(self) -> bool:
        """Phase 3: Execution - flow is now running in sandbox"""
        if self.current_state != SystemState.INVOKING:
            self.log_event("Cannot execute - system not in INVOKING state", "error")
            return False
        
        self.log_event("Flow execution starting in sandbox")
        return self.transition(SystemState.EXECUTING)
    
    def verify_results(self, results: Dict) -> bool:
        """Phase 4: Verification - check results and compliance"""
        if self.current_state != SystemState.EXECUTING:
            self.log_event("Cannot verify - system not in EXECUTING state", "error")
            return False
        
        self.log_event("Flow results received, verifying compliance")
        return self.transition(SystemState.VERIFYING, {"result_status": "received"})
    
    def terminate_session(self) -> bool:
        """Phase 5: Termination - clean shutdown and license to depart"""
        if self.current_state not in [SystemState.VERIFYING, SystemState.ERROR]:
            self.log_event("Cannot terminate from current state", "error")
            return False
        
        self.transition(SystemState.TERMINATING)
        self.log_event("=== SESSION TERMINATED SUCCESSFULLY ===")
        
        # Record session duration
        if self.start_time:
            duration = (datetime.now() - self.start_time).total_seconds()
            self.log_event(f"Session duration: {duration:.2f}s")
        
        # Return to IDLE
        self.transition(SystemState.IDLE)
        return True
    
    def force_reset(self):
        """Emergency reset - only from ERROR state, clears session"""
        if self.current_state != SystemState.ERROR:
            self.log_event("Cannot reset - system not in ERROR state", "error")
            return False
        
        self.log_event("EMERGENCY RESET PERFORMED")
        self.current_session_id = None
        self.start_time = None
        self.active_capabilities = []
        self.transition(SystemState.IDLE)
        return True
    
    # ===================== VALIDATION METHODS =====================
    
    def _verify_operator_token(self, token: str) -> bool:
        """Verify operator authentication token"""
        # Placeholder - will be connected to Authority module
        if not token:
            self.log_event("Operator token is missing", "error")
            return False
        
        self.log_event(f"Operator token verified")
        return True
    
    def _validate_environment(self, check: Dict) -> bool:
        """Validate system environment is clean and ready"""
        # Placeholder - will check:
        # - No leftover state from prior sessions
        # - Filesystem integrity
        # - Memory clean
        
        self.log_event("Environment validation passed")
        return True
    
    def _check_timing_window(self) -> bool:
        """Check if current time is within allowed invocation window"""
        # Placeholder - will connect to timing module for planetary hours
        self.log_event("Timing window check passed")
        return True
    
    def _validate_tools(self) -> bool:
        """Validate all tools (seals, pentacles, instruments) are initialized"""
        # Placeholder - will check that containment, security tools are ready
        self.log_event("Tools validation passed")
        return True
    
    def _verify_clean_slate(self) -> bool:
        """Verify no residual state from prior sessions"""
        # Placeholder - will check logs, memory, containment for any leftover state
        self.log_event("Clean slate verification passed")
        return True
    
    # ===================== STATE QUERY METHODS =====================
    
    def is_ready(self) -> bool:
        """Check if system is ready for invocation"""
        return self.current_state == SystemState.READY
    
    def is_executing(self) -> bool:
        """Check if a flow is currently executing"""
        return self.current_state in [SystemState.INVOKING, SystemState.EXECUTING]
    
    def is_in_error(self) -> bool:
        """Check if system is in error state"""
        return self.current_state == SystemState.ERROR
    
    def get_session_log(self) -> list:
        """Get the complete session log"""
        return self.session_log
    
    def get_current_session_id(self) -> Optional[str]:
        """Get the current session ID"""
        return self.current_session_id