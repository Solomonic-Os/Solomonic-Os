# Skeleton:
class SandboxPolicy:
    """Define what a service running in Triangle can do"""
    def __init__(self, service_id: str):
        self.allowed_syscalls: list = []
        self.forbidden_paths: list = []
        self.memory_limit: int = ...
        self.network_access: bool = False
    
    def validate_operation(self, syscall: str, resource: str) -> bool:
        # Can this service call this syscall on this resource?
        pass

class CircleProtection:
    """Define what the operator's environment is protected from"""
    def __init__(self):
        self.operator_memory_isolated = True
        self.operator_fs_readonly = True
        self.operator_network_restricted = True
    
    def verify_circle_integrity(self) -> bool:
        # Check that Circle hasn't been breached
        pass