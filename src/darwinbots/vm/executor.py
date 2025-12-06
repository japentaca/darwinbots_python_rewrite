"""
DNA Virtual Machine Executor for Darwinbots.
Executes DNA genes using a stack-based virtual machine.
"""

import math
import random
from typing import Dict, Any, Optional, Callable
from .stack import Stack


class Executor:
    """
    DNA VM executor. Runs DNA genes on a bot using a stack-basedVM.
    """
    
    def __init__(self, bot: Any):
        """
        Initialize the executor for a bot.
        
        Args:
            bot: Reference to the bot entity
        """
        self.bot = bot
        self.stack = Stack(max_size=1000)
        
        # Initialize operators
        self._init_operators()
        
    def _init_operators(self):
        """Initialize operator functions."""
        self.operators: Dict[str, Callable] = {
            # Arithmetic operators
            'add': lambda: self.stack.push(self.stack.pop() + self.stack.pop()),
            'sub': lambda: self._sub(),
            'mult': lambda: self.stack.push(self.stack.pop() * self.stack.pop()),
            'div': lambda: self._div(),
            'mod': lambda: self._mod(),
            'abs': lambda: self.stack.push(abs(self.stack.pop())),
            'sqrt': lambda: self.stack.push(math.sqrt(max(0, self.stack.pop()))),
            'pow': lambda: self._pow(),
            'floor': lambda: self.stack.push(math.floor(self.stack.pop())),
            
            # Comparison operators (push 1 for true, 0 for false)
            '=': lambda: self.stack.push(1 if self.stack.pop() == self.stack.pop() else 0),
            '!=': lambda: self.stack.push(1 if self.stack.pop() != self.stack.pop() else 0),
            '>': lambda: self._greater(),
            '<': lambda: self._less(),
            '>=': lambda: self._greater_eq(),
            '<=': lambda: self._less_eq(),
            '%=': lambda: self._approx_equal(),  # Almost equal within 10%
            
            # Logic operators
            'and': lambda: self.stack.push(1 if self.stack.pop() and self.stack.pop() else 0),
            'or': lambda: self.stack.push(1 if self.stack.pop() or self.stack.pop() else 0),
            'not': lambda: self.stack.push(1 if not self.stack.pop() else 0),
            
            # Stack manipulation
            'dup': lambda: self.stack.duplicate(),
            'swap': lambda: self.stack.swap(),
            'pop': lambda: self.stack.pop(),
            'clear': lambda: self.stack.clear(),
            
            # Random/Math
            'rnd': lambda: self.stack.push(random.randint(0, int(self.stack.pop()))),
            'sin': lambda: self.stack.push(math.sin(self.stack.pop() / 1000.0)),
            'cos': lambda: self.stack.push(math.cos(self.stack.pop() / 1000.0)),
            
            # Special
            'inc': lambda: self._increment(),
            'dec': lambda: self._decrement(),
        }
    
    def _sub(self):
        """Subtract: second - first (order matters)."""
        first = self.stack.pop()
        second = self.stack.pop()
        self.stack.push(second - first)
    
    def _div(self):
        """Divide: second / first (avoid division by zero)."""
        divisor = self.stack.pop()
        dividend = self.stack.pop()
        if divisor != 0:
            self.stack.push(dividend / divisor)
        else:
            self.stack.push(0)
    
    def _mod(self):
        """Modulo: second % first."""
        divisor = self.stack.pop()
        dividend = self.stack.pop()
        if divisor != 0:
            self.stack.push(dividend % divisor)
        else:
            self.stack.push(0)
    
    def _pow(self):
        """Power: second ^ first."""
        exponent = self.stack.pop()
        base = self.stack.pop()
        self.stack.push(base ** exponent)
    
    def _greater(self):
        """Greater than: second > first."""
        first = self.stack.pop()
        second = self.stack.pop()
        self.stack.push(1 if second > first else 0)
    
    def _less(self):
        """Less than: second < first."""
        first = self.stack.pop()
        second = self.stack.pop()
        self.stack.push(1 if second < first else 0)
    
    def _greater_eq(self):
        """Greater than or equal: second >= first."""
        first = self.stack.pop()
        second = self.stack.pop()
        self.stack.push(1 if second >= first else 0)
    
    def _less_eq(self):
        """Less than or equal: second <= first."""
        first = self.stack.pop()
        second = self.stack.pop()
        self.stack.push(1 if second <= first else 0)
    
    def _approx_equal(self):
        """Approximately equal (within 10%)."""
        first = self.stack.pop()
        second = self.stack.pop()
        if first == 0 and second == 0:
            self.stack.push(1)
        elif first == 0 or second == 0:
            self.stack.push(0)
        else:
            ratio = abs(first - second) / max(abs(first), abs(second))
            self.stack.push(1 if ratio <= 0.1 else 0)
    
    def _increment(self):
        """Increment a sysvar by top of stack."""
        value = self.stack.pop()
        addr = self.stack.pop()
        current = self.read_sysvar(int(addr))
        self.write_sysvar(int(addr), current + value)
    
    def _decrement(self):
        """Decrement a sysvar by top of stack."""
        value = self.stack.pop()
        addr = self.stack.pop()
        current = self.read_sysvar(int(addr))
        self.write_sysvar(int(addr), current - value)
    
    def read_sysvar(self, addr: int) -> float:
        """
        Read a sysvar (sensor/memory location).
        
        Args:
            addr: Sysvar address
            
        Returns:
            Value at the address
        """
        # Sensors (read-only)
        if addr == 51:  # .eye1
            return self.bot.eyes[0] if hasattr(self.bot, 'eyes') else 0
        elif addr == 52:  # .eye2
            return self.bot.eyes[1] if hasattr(self.bot, 'eyes') else 0
        elif addr == 53:  # .eye3
            return self.bot.eyes[2] if hasattr(self.bot, 'eyes') else 0
        elif addr == 54:  # .eye4
            return self.bot.eyes[3] if hasattr(self.bot, 'eyes') else 0
        elif addr == 55:  # .eye5 (main eye)
            return self.bot.eyes[4] if hasattr(self.bot, 'eyes') else 0
        elif addr == 56:  # .eye6
            return self.bot.eyes[5] if hasattr(self.bot, 'eyes') else 0
        elif addr == 57:  # .eye7
            return self.bot.eyes[6] if hasattr(self.bot, 'eyes') else 0
        elif addr == 58:  # .eye8
            return self.bot.eyes[7] if hasattr(self.bot, 'eyes') else 0
        elif addr == 59:  # .eye9
            return self.bot.eyes[8] if hasattr(self.bot, 'eyes') else 0
        
        # Bot properties
        elif addr == 1:  # .nrg
            return self.bot.energy
        elif addr == 2:  # .body
            return self.bot.body
        elif addr == 3:  # .aim
            return self.bot.aim
        elif addr == 4:  # .x
            return self.bot.x
        elif addr == 5:  # .y
            return self.bot.y
        elif addr == 10:  # .robage
            return self.bot.age
        
        # Refvars (reference to target in .eye5)
        elif addr == 200:  # .refage
            return self.bot.ref_age if hasattr(self.bot, 'ref_age') else 0
        elif addr == 201:  # .refveldx
            return self.bot.ref_veldx if hasattr(self.bot, 'ref_veldx') else 0
        elif addr == 202:  # .refvelup
            return self.bot.ref_velup if hasattr(self.bot, 'ref_velup') else 0
        elif addr == 210:  # .refeye
            return self.bot.ref_eye_count if hasattr(self.bot, 'ref_eye_count') else 0
        elif addr == 211:  # .myeye
            return 9  # Always 9 eyes for now
        
        # Velocities
        elif addr == 20:  # .vx
            return self.bot.vx
        elif addr == 21:  # .vy
            return self.bot.vy
        
        # Generic memory (custom variables)
        else:
            return self.bot.memory.get(addr, 0)
    
    def write_sysvar(self, addr: int, value: float):
        """
        Write to a sysvar (actuator/memory location).
        
        Args:
            addr: Sysvar address
            value: Value to write
        """
        # Movement actuators
        if addr == 30:  # .up
            self.bot.vel_up = value
        elif addr == 31:  # .dn
            self.bot.vel_dn = value
        elif addr == 32:  # .dx
            self.bot.vel_dx = value
        elif addr == 33:  # .sx
            self.bot.vel_sx = value
        
        # Aim actuators
        elif addr == 40:  # .aimdx
            self.bot.aim_dx = value
        elif addr == 41:  # .aimsx
            self.bot.aim_sx = value
        
        # Shooting
        elif addr == 50:  # .shoot
            self.bot.shoot_val = value
        elif addr == 60:  # .shootval (strength)
            self.bot.shoot_strength = value
        
        # Reproduction
        elif addr == 70:  # .repro
            self.bot.repro = value
        
        # Tie management
        elif addr == 80:  # .tie
            self.bot.tie_num = int(value)
        elif addr == 81:  # .deltie
            self.bot.del_tie = int(value)
        elif addr == 90:  # .sharenrg
            self.bot.share_nrg = value
        elif addr == 91:  # .sharewaste
            self.bot.share_waste = value
        
        # Generic memory (custom variables)
        else:
            if not hasattr(self.bot, 'memory'):
                self.bot.memory = {}
            self.bot.memory[addr] = value
    
    def execute_command(self, token: str) -> bool:
        """
        Execute a single command token.
        
        Args:
            token: Command token to execute
            
        Returns:
            True if command was executed, False if unknown
        """
        # Check if it's a number
        try:
            value = float(token)
            self.stack.push(value)
            return True
        except ValueError:
            pass
        
        # Check if it's a sysvar read (starts with *)
        if token.startswith('*'):
            sysvar_name = token[1:]  # Remove *
            addr = self.sysvar_name_to_addr(sysvar_name)
            if addr is not None:
                value = self.read_sysvar(addr)
                self.stack.push(value)
                return True
        
        # Check if it's a sysvar write (starts with .)
        if token.startswith('.'):
            sysvar_name = token[1:]  # Remove .
            addr = self.sysvar_name_to_addr(sysvar_name)
            if addr is not None:
                # Next token should be 'store'
                return True  # Handled by store command
        
        # Check if it's store command
        if token == 'store':
            addr = self.stack.pop()
            value = self.stack.pop()
            self.write_sysvar(int(addr), value)
            return True
        
        # Check if it's an operator
        if token in self.operators:
            self.operators[token]()
            return True
        
        return False
    
    def sysvar_name_to_addr(self, name: str) -> Optional[int]:
        """
        Convert sysvar name to address.
        
        Args:
            name: Sysvar name (without * or .)
            
        Returns:
            Address or None if unknown
        """
        mapping = {
            'nrg': 1, 'body': 2, 'aim': 3, 'x': 4, 'y': 5,
            'robage': 10,
            'vx': 20, 'vy': 21,
            'up': 30, 'dn': 31, 'dx': 32, 'sx': 33,
            'aimdx': 40, 'aimsx': 41,
            'shoot': 50, 'shootval': 60,
            'repro': 70,
            'tie': 80, 'deltie': 81, 'tiepres': 82,
            'sharenrg': 90, 'sharewaste': 91,
            'eye1': 51, 'eye2': 52, 'eye3': 53, 'eye4': 54, 'eye5': 55,
            'eye6': 56, 'eye7': 57, 'eye8': 58, 'eye9': 59,
            'refage': 200, 'refveldx': 201, 'refvelup': 202,
            'refeye': 210, 'myeye': 211,
            'multi': 1000,  # Multiplier for tie sharing
        }
        
        # Handle special cases for named sysvars
        if name in mapping:
            return mapping[name]
        
        # Handle direct numeric addresses
        try:
            return int(name)
        except ValueError:
            return None
    
    def execute_gene(self, gene: Any) -> bool:
        """
        Execute a gene (conditions + body).
        
        Args:
            gene: Gene object to execute
            
        Returns:
            True if gene was executed (conditions passed), False otherwise
        """
        # Clear the stack
        self.stack.clear()
        
        # Execute condition commands
        for token in gene.conditions:
            self.execute_command(token)
        
        # Check if condition evaluates to true
        # If stack has a value > 0, condition is true
        if self.stack.size() > 0:
            result = self.stack.pop()
            if result <= 0:
                return False  # Condition failed
        
        # Clear stack for body execution
        self.stack.clear()
        
        # Execute body commands
        for token in gene.body:
            self.execute_command(token)
        
        return True
