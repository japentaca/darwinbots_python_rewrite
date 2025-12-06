"""
DNA parser for Darwinbots.
Parses DNA text format into executable gene structures.
"""

import re
from typing import List, Dict, Any, Tuple
from enum import Enum


class CondType(Enum):
    """Types of conditions in DNA."""
    START = "start"  # 'cond' or 'start'
    STOP = "stop"   # 'stop' or 'end'
    ELSE = "else"   # 'else'


class Gene:
    """
    Represents a single gene in the DNA.
    A gene consists of conditions and a body of commands.
    """
    
    def __init__(self, gene_num: int):
        """
        Initialize a gene.
        
        Args:
            gene_num: Gene number (1, 2, 3, etc.)
        """
        self.gene_num = gene_num
        self.conditions: List[str] = []  # Condition commands before 'start'
        self.body: List[str] = []        # Body commands between 'start' and 'stop'
        self.enabled = True               # Whether this gene is active
        
    def __repr__(self) -> str:
        return f"Gene({self.gene_num}, cond={len(self.conditions)}, body={len(self.body)})"


def tokenize(line: str) -> List[str]:
    """
    Tokenize a line of DNA code.
    
    Args:
        line: Line of DNA code
        
    Returns:
        List of tokens
    """
    # Remove comments (everything after ')
    comment_pos = line.find("'")
    if comment_pos >= 0:
        line = line[:comment_pos]
    
    # Split on whitespace
    tokens = line.strip().split()
    return tokens


def parse_dna(dna_text: str) -> List[Gene]:
    """
    Parse DNA text into a list of genes.
    
    DNA format:
        'Gene 1
        cond
        [condition commands]
        start
        [body commands]
        stop
        
    Args:
        dna_text: DNA text to parse
        
    Returns:
        List of Gene objects
    """
    lines = dna_text.split('\n')
    genes: List[Gene] = []
    current_gene: Gene = None
    in_body = False
    
    for line in lines:
        tokens = tokenize(line)
        
        if not tokens:
            continue
            
        first_token = tokens[0].lower()
        
        # Check for gene marker
        if first_token == "'gene":
            # Create new gene
            gene_num = int(tokens[1]) if len(tokens) > 1 else len(genes) + 1
            current_gene = Gene(gene_num)
            genes.append(current_gene)
            in_body = False
            continue
        
        # Skip if no current gene
        if current_gene is None:
            # Auto-create gene 1 if not specified
            current_gene = Gene(1)
            genes.append(current_gene)
        
        # Check for control keywords
        if first_token in ['cond', 'start']:
            in_body = True
            continue
        elif first_token in ['stop', 'end']:
            in_body = False
            continue
        elif first_token == 'else':
            # Else is a special marker, not a command
            continue
        
        # Add tokens to appropriate section
        if in_body:
            current_gene.body.extend(tokens)
        else:
            current_gene.conditions.extend(tokens)
    
    return genes


def parse_dna_file(filepath: str) -> List[Gene]:
    """
    Parse a DNA file.
    
    Args:
        filepath: Path to DNA file
        
    Returns:
        List of Gene objects
    """
    with open(filepath, 'r') as f:
        dna_text = f.read()
    return parse_dna(dna_text)


def load_bot_from_file(filepath: str) -> Dict[str, Any]:
    """
    Load a bot definition from a file.
    The file may contain DNA and other bot parameters.
    
    Args:
        filepath: Path to bot file
        
    Returns:
        Dictionary with 'dna' (genes) and other parameters
    """
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Parse DNA
    genes = parse_dna(content)
    
    # Extract any other parameters (placeholder for now)
    # Could parse special comments like 'Parameter: value
    
    return {
        'dna': genes,
        'name': filepath.split('\\')[-1].replace('.txt', ''),
    }
