"""Parser and evaluator for the educational configuration language (Variant 6)."""

import re
from lark import Lark, Transformer


GRAMMAR = r"""
    start: statement*
    
    ?statement: dict_expr
              | array
              | const_decl
              | const_eval
    
    const_decl: name ":=" value
    const_eval: "?(" expression ")"
    
    dict_expr: "$[" [pair ("," pair)*] "]"
    pair: name ":" value
    name: NAME
    
    array: "{" [value ("," value)*] "}"
    
    value: NUMBER -> number
         | STRING -> string
         | array -> array
         | dict_expr -> dict_expr
         | name -> var
    
    ?expression: expression "+" term -> add
               | expression "-" term -> sub
               | term
               
    ?term: term "*" factor -> mul
         | term "/" factor -> div
         | factor
         
    ?factor: NUMBER -> number
           | name -> var
           | "print(" expression ")" -> print_func
           | "sort(" array ")" -> sort_func
           | "(" expression ")"
    
    NUMBER: /[+-]?\d+\.\d+/
    NAME: /[_a-zA-Z]+/
    STRING: /"[^"]*"/
    
    %import common.WS
    %ignore WS
"""


class ConfigTransformer(Transformer):
    """Transforms the parse tree into Python objects and evaluates expressions."""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Convert string to float."""
        return float(items[0])

    def string(self, items):
        """Remove quotes from string."""
        return str(items[0]).strip('"')

    def name(self, items):
        """Extract name."""
        return str(items[0])

    def var(self, items):
        """Get variable value."""
        name = items[0]
        if name not in self.constants:
            raise ValueError(f"Undefined variable: {name}")
        return self.constants[name]

    def array(self, items):
        """Process array."""
        return list(items)

    def pair(self, items):
        """Process key-value pair."""
        return (str(items[0]), items[1])

    def dict_expr(self, items):
        """Process dictionary."""
        return dict(items)

    def const_decl(self, items):
        """Process constant declaration."""
        name = str(items[0])
        value = items[1]
        self.constants[name] = value
        return None

    def const_eval(self, items):
        """Process constant evaluation."""
        return items[0]

    def add(self, items):
        """Addition."""
        return items[0] + items[1]

    def sub(self, items):
        """Subtraction."""
        return items[0] - items[1]

    def mul(self, items):
        """Multiplication."""
        return items[0] * items[1]

    def div(self, items):
        """Division."""
        return items[0] / items[1]

    def print_func(self, items):
        """Print function."""
        print(items[0])
        return items[0]

    def sort_func(self, items):
        """Sort function."""
        return sorted(items[0])

    def start(self, items):
        """Return the root result."""
        result = {}
        for item in items:
            if isinstance(item, dict):
                result.update(item)
        return result


def parse_text(text):
    """Parse the input text and return the result dictionary."""
    cleaned_text = re.sub(r"\\[^\n]*", "", text)
    cleaned_text = re.sub(r"(?s)=begin.*?=cut", "", cleaned_text)

    parser = Lark(GRAMMAR, parser="lalr")
    tree = parser.parse(cleaned_text)
    transformer = ConfigTransformer()
    return transformer.transform(tree)