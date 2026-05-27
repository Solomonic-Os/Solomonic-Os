# services/modules/io/botis.py
"""
Botis — I/O & Perception Domain

Name: Botis
Domain: I/O & Perception
Class: io

Purpose: Inspect state, reveal truth, gather observations without altering anything.

Contract:
  - Inputs: target_id, query, context
  - Outputs: observation, metadata
  - Side Effects: None (pure read-only)
  - Capabilities Required: read_state, inspect
  - Forbidden Actions: writing to memory, calling other domains, transforming data
  - Failure Modes: target not found, permission denied, partial observation
  - Determinism: Deterministic
  - Safety Notes: BOTIS MUST NEVER MUTATE ANYTHING. Pure function. All logging delegated.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class BotisError(Exception):
    """Botis-specific error"""
    pass


class Botis:
    """
    Botis Daemon - Truth Revealer and State Inspector
    
    Inspects the current state of a target without modifying it.
    Returns observations and metadata.
    Pure read-only operation.
    """
    
    def __init__(self):
        self.name = "Botis"
        self.domain = "io"
        self.capabilities = ["read_state", "inspect"]
    
    def inspect(self, target_id: str, query: Optional[Dict] = None, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Inspect a target and return its current state.
        
        Args:
            target_id: What to inspect (e.g., "memory:state_key" or "system:config")
            query: Optional filters/fields to inspect (e.g., {"fields": ["status", "timestamp"]})
            context: Invocation context (session_id, operator, etc.)
        
        Returns:
            {
                'status': 'success' | 'failure',
                'output': {
                    'observation': <state_snapshot>,
                    'metadata': {
                        'target': str,
                        'timestamp': str,
                        'integrity_verified': bool,
                        'query_applied': bool
                    }
                },
                'error': str or None
            }
        
        Raises:
            BotisError: If inspection fails
        """
        
        logger.info(f"Botis.inspect() called: target={target_id}")
        
        try:
            # Parse target_id (e.g., "memory:state_key" → domain="memory", key="state_key")
            domain, key = self._parse_target(target_id)
            
            # Mock implementation: retrieve state from target
            # In real system, this would query Memory domain for the actual state
            observation = self._retrieve_state(domain, key, query)
            
            # Verify integrity (optionally)
            integrity_ok = self._verify_integrity(observation)
            
            # Construct metadata
            metadata = {
                'target': target_id,
                'timestamp': datetime.now().isoformat(),
                'integrity_verified': integrity_ok,
                'query_applied': query is not None,
                'source': 'Botis'
            }
            
            # Return result in standard envelope
            return {
                'status': 'success',
                'output': {
                    'observation': observation,
                    'metadata': metadata
                },
                'error': None
            }
        
        except BotisError as e:
            logger.error(f"Botis.inspect() failed: {e}")
            return {
                'status': 'failure',
                'output': None,
                'error': str(e)
            }
        
        except Exception as e:
            logger.error(f"Botis.inspect() unexpected error: {e}")
            return {
                'status': 'failure',
                'output': None,
                'error': f"Unexpected error: {e}"
            }
    
    def _parse_target(self, target_id: str) -> tuple:
        """
        Parse target_id into domain and key.
        Examples:
          "memory:user_profile" → ("memory", "user_profile")
          "system:config" → ("system", "config")
        """
        if ':' not in target_id:
            raise BotisError(f"Invalid target_id format: {target_id}")
        
        parts = target_id.split(':', 1)
        return parts[0], parts[1]
    
    def _retrieve_state(self, domain: str, key: str, query: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Retrieve state from the specified domain.
        
        In the real system, this would:
          1. Check permission via Security
          2. Query the appropriate domain (Memory, System, etc.)
          3. Apply filters from query
        
        For MVP, we mock it with synthetic data.
        """
        
        # Mock data store
        mock_state = {
            'memory': {
                'user_profile': {
                    'id': 'user_001',
                    'name': 'Alice',
                    'status': 'active',
                    'created_at': '2026-05-01T10:00:00Z'
                },
                'config': {
                    'version': '1.0',
                    'encryption': 'enabled',
                    'debug_mode': False
                }
            },
            'system': {
                'status': {
                    'uptime_seconds': 3600,
                    'memory_used': 256,
                    'sessions_active': 1
                },
                'containment': {
                    'circle_status': 'active',
                    'triangle_status': 'ready',
                    'breaches': 0
                }
            }
        }
        
        # Retrieve the state
        if domain not in mock_state:
            raise BotisError(f"Domain not found: {domain}")
        
        if key not in mock_state[domain]:
            raise BotisError(f"Key not found: {domain}:{key}")
        
        state = mock_state[domain][key]
        
        # Apply filters if query is provided
        if query and 'fields' in query:
            state = self._apply_field_filter(state, query['fields'])
        
        return state
    
    def _apply_field_filter(self, state: Dict, fields: list) -> Dict:
        """Apply field filter to state"""
        if not isinstance(state, dict):
            return state
        
        filtered = {}
        for field in fields:
            if field in state:
                filtered[field] = state[field]
        
        return filtered if filtered else state
    
    def _verify_integrity(self, observation: Dict) -> bool:
        """
        Verify integrity of observation.
        In real system, this would check checksums, signatures, etc.
        """
        # For MVP, always return True
        return True
    
    def check_environment_clean(self, checks: list) -> Dict[str, Any]:
        """
        Check if environment is clean (no leftover state from prior sessions).
        Used during bootstrap.
        
        Args:
            checks: List of things to check (e.g., ["filesystem", "memory", "sessions"])
        
        Returns:
            {
                'status': 'success',
                'output': {
                    'results': {
                        'filesystem': True,
                        'memory': True,
                        'sessions': True
                    }
                }
            }
        """
        
        logger.info(f"Botis.check_environment_clean() called: checks={checks}")
        
        results = {}
        for check in checks:
            # Mock check results
            results[check] = self._run_check(check)
        
        all_passed = all(results.values())
        
        return {
            'status': 'success' if all_passed else 'failure',
            'output': {
                'results': results
            },
            'error': None if all_passed else "Some environment checks failed"
        }
    
    def _run_check(self, check_type: str) -> bool:
        """Run a specific environment check"""
        # Mock implementation
        checks = {
            'filesystem': True,
            'memory': True,
            'sessions': True,
            'containment': True
        }
        return checks.get(check_type, False)


# Singleton instance
botis = Botis()

# Export the entry point for the flow engine
def inspect(target_id: str, query: Optional[Dict] = None, context: Optional[Dict] = None) -> Dict[str, Any]:
    """Entry point for Botis.inspect()"""
    return botis.inspect(target_id, query, context)

def check_environment_clean(checks: list) -> Dict[str, Any]:
    """Entry point for Botis.check_environment_clean()"""
    return botis.check_environment_clean(checks)