import re

class Token(str):
    def __new__(cls, value, type, pos):
        obj = super().__new__(cls, value)
        obj.type = type
        obj.pos = pos
        return obj

    def __repr__(self):
        return f"Token({super().__repr__()}, {self.type}, {self.pos})"

class Tokenizer:
    TOKEN_SPEC = [
        ('NUMBER',     r'\d+\.\d+|\d+'),
        ('STRING',     r'"[^"]*"'),
        ('IDENT',      r'[A-Za-z_][A-Za-z0-9_\$]*'),
        ('COLON',      r':'),
        ('SEMICOLON',  r';'),
        ('COMMA',      r','),
        ('OP_REL',     r'<=|>=|<>|!=|<|>|='),
        ('OP_ARITH',   r'[+\-*/%^]'),
        ('SYMBOL',     r'[()]'),
        ('WHITESPACE', r'\s+'),
        ('MISMATCH',   r'.'),
    ]

    def __init__(self, text):
        self.text = text
        self.tokens = []
        self._tokenize()

    def _tokenize(self):
        regex = '|'.join('(?P<%s>%s)' % pair for pair in self.TOKEN_SPEC)
        for mo in re.finditer(regex, self.text):
            kind = mo.lastgroup
            value = mo.group()
            pos = mo.start()
            if kind == 'WHITESPACE':
                continue
            elif kind == 'MISMATCH':
                # For now, just ignore or treat as unknown
                continue
            
            # Special case for strings: strip quotes
            # Wait, no, the Parser currently expects quotes if it uses t.startswith('"')
            # Let's check Parser's parse_factor and LET logic.
            # parser.py: 165: if t.startswith('"'): return t.strip('"')
            # So let's KEEP them as is.
            
            self.tokens.append(Token(value, kind, pos))

    def get_tokens(self):
        return self.tokens
