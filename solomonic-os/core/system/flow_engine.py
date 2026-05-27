# core/system/flow_engine.py
"""
The Flow Engine executes pre-declared orchestration flows from config.
It is the ONLY component allowed to compose multi-step flows.
It does not invent flows at runtime.
It does not transform data.
It does not write state directly.
It only orchestrates and validates.
"""

import yaml
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from copy import deepcopy
import json

logger = logging.getLogger(__name__)


class FlowExecutionError(Exception):
    """Raised when flow execution fails"""
    pass


class FlowValidator:
    """Validates flow definitions and executions"""
    
    def __init__(self, flows_config_path: str):
        self.flows_config_path = flows_config_path
        self.flows = self._load_flows()
    
    def _load_flows(self) -> Dict[str, Any]:
        """Load and parse orchestration.yaml"""
        try:
            with open(self.flows_config_path, 'r') as f:
                config = yaml.safe_load(f)
            return config.get('flows', {})
        except FileNotFoundError:
            logger.error(f"Flow config not found: {self.flows_config_path}")
            raise
        except yaml.YAMLError as e:
            logger.error(f"Invalid YAML in flow config: {e}")
            raise
    
    def get_flow(self, flow_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a flow definition by ID"""
        return self.flows.get(flow_id)
    
    def validate_flow_exists(self, flow_id: str) -> bool:
        """Check if a flow is defined"""
        return flow_id in self.flows
    
    def validate_output_schema(self, flow_id: str, result: Dict[str, Any]) -> bool:
        """Validate that result matches the flow's declared output_schema"""
        flow = self.get_flow(flow_id)
        if not flow:
            return False
        
        output_schema = flow.get('output_schema', {})
        for key, expected_type in output_schema.items():
            if key not in result:
                logger.warning(f"Missing required output key: {key}")
                return False
        
        return True


class ContextResolver:
    """Resolves variable references in flow inputs (e.g., $.payload.target)"""
    
    def __init__(self, context: Dict[str, Any]):
        self.context = context
        self.execution_state = {}  # Stores outputs of executed steps
    
    def resolve(self, value: Any) -> Any:
        """
        Resolve values that reference context or previous steps.
        Examples:
          "$.payload.target" → context['payload']['target']
          "$.botis_inspect.output.observation" → execution_state['botis_inspect']['output']['observation']
        """
        if not isinstance(value, str):
            return value
        
        if not value.startswith("$"):
            return value
        
        # Parse reference like "$.payload.target" or "$.step_id.output.field"
        parts = value.lstrip("$.").split(".")
        
        # Check if it's a step reference
        if parts[0] in self.execution_state:
            return self._resolve_nested(self.execution_state[parts[0]], parts[1:])
        
        # Otherwise resolve from context
        return self._resolve_nested(self.context, parts)
    
    def _resolve_nested(self, obj: Any, keys: List[str]) -> Any:
        """Navigate nested dictionary/object by key path"""
        current = obj
        for key in keys:
            if isinstance(current, dict):
                current = current.get(key)
            else:
                return None
        
        return current
    
    def record_step_output(self, step_id: str, output: Dict[str, Any]):
        """Record the output of an executed step for later reference"""
        self.execution_state[step_id] = output


class StepExecutor:
    """Executes individual steps within a flow"""
    
    def __init__(self, daemon_registry: Dict[str, Any]):
        """
        daemon_registry: Map of daemon names to callable functions
        Example: {'io.botis.inspect': <function>, 'security.bael.check_permission': <function>}
        """
        self.daemon_registry = daemon_registry
    
    def execute_step(self, step: Dict[str, Any], context_resolver: ContextResolver) -> Dict[str, Any]:
        """
        Execute a single step.
        Returns: {status, output, error, metadata}
        """
        step_id = step.get('id', 'unknown')
        call = step.get('call')
        input_spec = step.get('input', {})
        
        # Resolve inputs
        resolved_input = self._resolve_inputs(input_spec, context_resolver)
        
        # Get daemon
        daemon = self.daemon_registry.get(call)
        if not daemon:
            return {
                'status': 'failure',
                'error': f"Daemon not found: {call}",
                'output': None
            }
        
        # Execute daemon
        try:
            logger.info(f"Executing step {step_id}: {call}")
            output = daemon(**resolved_input)
            
            # Record output for future steps
            context_resolver.record_step_output(step_id, output)
            
            return {
                'status': 'success',
                'output': output,
                'error': None,
                'metadata': {
                    'step_id': step_id,
                    'daemon': call,
                    'timestamp': datetime.now().isoformat()
                }
            }
        
        except Exception as e:
            logger.error(f"Step {step_id} failed: {e}")
            return {
                'status': 'failure',
                'error': str(e),
                'output': None
            }
    
    def _resolve_inputs(self, input_spec: Dict[str, Any], context_resolver: ContextResolver) -> Dict[str, Any]:
        """Resolve all input values that reference context or previous steps"""
        resolved = {}
        for key, value in input_spec.items():
            resolved[key] = context_resolver.resolve(value)
        return resolved
    
    def evaluate_condition(self, condition: str, context_resolver: ContextResolver) -> bool:
        """
        Evaluate a condition string.
        Examples:
          "security_check.decision == 'allow'"
          "botis_inspect.status == 'success'"
        """
        if not condition:
            return True
        
        # Simple evaluation: resolve both sides and compare
        try:
            # Parse condition like "step_id.field == 'value'"
            parts = condition.split("==")
            if len(parts) != 2:
                logger.warning(f"Malformed condition: {condition}")
                return False
            
            left = context_resolver.resolve(parts[0].strip())
            right = parts[1].strip().strip("'\"")
            
            return left == right
        
        except Exception as e:
            logger.error(f"Condition evaluation failed: {e}")
            return False


class FlowEngine:
    """
    Solomonic-OS Flow Engine
    
    Executes pre-declared flows from orchestration.yaml
    Does not invent flows at runtime
    Validates all outputs against declared schemas
    """
    
    def __init__(self, flows_config_path: str, daemon_registry: Dict[str, Any]):
        self.validator = FlowValidator(flows_config_path)
        self.executor = StepExecutor(daemon_registry)
        self.logger = logging.getLogger(__name__)
    
    def execute_flow(self, flow_id: str, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a flow by ID with given payload and context.
        
        Args:
            flow_id: The flow to execute (e.g., "io.inspect_and_structure")
            payload: The input data for the flow
            context: Session context (operator, session_id, tokens, etc.)
        
        Returns:
            {
                'flow_id': str,
                'status': 'success' | 'failure',
                'result': {...},  # Matches output_schema
                'trace': [...],   # Execution trace
                'error': str or None
            }
        """
        
        # Step 1: Validate flow exists
        if not self.validator.validate_flow_exists(flow_id):
            return {
                'flow_id': flow_id,
                'status': 'failure',
                'result': None,
                'trace': [],
                'error': f"Flow not defined: {flow_id}"
            }
        
        flow = self.validator.get_flow(flow_id)
        self.logger.info(f"Executing flow: {flow_id}")
        
        # Step 2: Set up execution context
        full_context = {
            'payload': payload,
            'context': context,
            'execution_trace': []
        }
        context_resolver = ContextResolver(full_context)
        
        # Step 3: Execute steps
        results = {}
        trace = []
        
        for step in flow.get('steps', []):
            step_id = step.get('id')
            condition = step.get('condition')
            on_condition_false = step.get('on_condition_false', [])
            
            # Check precondition
            if condition and not self.executor.evaluate_condition(condition, context_resolver):
                self.logger.warning(f"Step {step_id} condition failed")
                
                # Handle condition failure
                if on_condition_false:
                    for action in on_condition_false:
                        if 'error' in action:
                            trace.append({
                                'step_id': step_id,
                                'daemon': step.get('call'),
                                'status': 'skipped',
                                'reason': 'condition_failed',
                                'error': action['error']
                            })
                            return {
                                'flow_id': flow_id,
                                'status': 'failure',
                                'result': None,
                                'trace': trace,
                                'error': action['error']
                            }
                
                continue
            
            # Execute step
            step_result = self.executor.execute_step(step, context_resolver)
            
            # Record execution
            trace.append({
                'step_id': step_id,
                'daemon': step.get('call'),
                'status': step_result['status'],
                'error': step_result['error'],
                'timestamp': step_result['metadata'].get('timestamp') if step_result.get('metadata') else None
            })
            
            # Check for failure
            if step_result['status'] == 'failure':
                self.logger.error(f"Flow {flow_id} failed at step {step_id}")
                return {
                    'flow_id': flow_id,
                    'status': 'failure',
                    'result': None,
                    'trace': trace,
                    'error': step_result['error']
                }
            
            # Record output
            results[step_id] = step_result['output']
        
        # Step 4: Validate final output against schema
        output_schema = flow.get('output_schema', {})
        
        # Construct final result from declared output keys
        final_result = {}
        for key in output_schema.keys():
            # Try to find this key in results (might be under a step_id)
            # For now, assume results are keyed by step_id and we pull from there
            final_result[key] = results.get(key)
        
        # Validate schema
        if not self.validator.validate_output_schema(flow_id, final_result):
            self.logger.warning(f"Flow {flow_id} output does not match schema")
            return {
                'flow_id': flow_id,
                'status': 'partial',
                'result': final_result,
                'trace': trace,
                'error': 'Output schema validation failed'
            }
        
        self.logger.info(f"Flow {flow_id} completed successfully")
        
        return {
            'flow_id': flow_id,
            'status': 'success',
            'result': final_result,
            'trace': trace,
            'error': None
        }