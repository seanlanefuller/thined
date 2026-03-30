import re
import math
import random
import json
import subprocess
import os
import time
from tokenizer import Tokenizer, Token

class Parser:
    def __init__(self, tokens, variables, fb_state=None):
        self.tokens = tokens
        self.pos = 0
        self.vars = variables
        self.fb_state = fb_state or {}

    def _ni(self, a):
        if isinstance(a, float) and a.is_integer(): return int(a)
        return a

    def peek(self): return self.tokens[self.pos] if self.pos < len(self.tokens) else None
    def consume(self):
        t = self.peek()
        self.pos += 1
        return t

    def parse_expr(self):
        res = self.parse_and()
        while self.peek() and self.peek().upper() == 'OR':
            self.consume(); res = 1.0 if (res or self.parse_and()) else 0.0
        return res

    def parse_and(self):
        res = self.parse_not()
        while self.peek() and self.peek().upper() == 'AND':
            self.consume(); res = 1.0 if (res and self.parse_not()) else 0.0
        return res

    def parse_not(self):
        if self.peek() and self.peek().upper() == 'NOT':
            self.consume(); return 1.0 if not self.parse_not() else 0.0
        return self.parse_rel()

    def parse_rel(self):
        res = self.parse_add()
        op = self.peek()
        if op and op.type == 'OP_REL':
            self.consume(); right = self.parse_add()
            if op == '=': res = 1.0 if res == right else 0.0
            elif op in ('<>', '!='): res = 1.0 if res != right else 0.0
            elif op == '<': res = 1.0 if res < right else 0.0
            elif op == '>': res = 1.0 if res > right else 0.0
            elif op == '<=': res = 1.0 if res <= right else 0.0
            elif op == '>=': res = 1.0 if res >= right else 0.0
        return res

    def parse_add(self):
        res = self.parse_mul()
        while self.peek() in ('+', '-'):
            op = self.consume(); right = self.parse_mul()
            if op == '+':
                if isinstance(res, str) or isinstance(right, str): res = str(res) + str(right)
                else: res += right
            else: res -= right
        return res

    def parse_mul(self):
        res = self.parse_unary()
        while self.peek() in ('*', '/', '%'):
            op = self.consume(); right = self.parse_unary()
            if op == '*': res *= right
            elif op == '/': res = res / right if right != 0 else 0
            elif op == '%': res %= right
        return res

    def parse_unary(self):
        if self.peek() == '-': self.consume(); return -self.parse_unary()
        if self.peek() == '+': self.consume(); return self.parse_unary()
        return self.parse_pow()

    def parse_pow(self):
        res = self.parse_factor()
        if self.peek() == '^': self.consume(); res = res ** self.parse_pow()
        return res

    def parse_factor(self):
        t = self.consume()
        if not t: return 0
        if t == '(':
            res = self.parse_expr()
            if self.peek() == ')': self.consume()
            return res
        if t.type == 'STRING': return str(t).strip('"')
        if t.type == 'NUMBER':
            val = str(t)
            return float(val) if '.' in val else int(val)
        
        name = t.upper()
        if self.peek() == '(':
            self.consume(); args = []
            if self.peek() != ')':
                args.append(self.parse_expr())
                while self.peek() == ',': self.consume(); args.append(self.parse_expr())
            if self.peek() == ')': self.consume()
            
            if name == 'RND':
                if not args: return random.random()
                limit = int(args[0])
                return random.randint(1, limit) if limit > 1 else random.random()
            elif name == 'SIN': return math.sin(args[0])
            elif name == 'COS': return math.cos(args[0])
            elif name == 'TAN': return math.tan(args[0])
            elif name == 'SQRT': return math.sqrt(args[0])
            elif name == 'ABS': return abs(args[0])
            elif name == 'INT': return int(args[0])
            elif name == 'LEN': return len(str(args[0]))
            elif name in {'STR', 'STR$'}: return str(args[0])
            elif name == 'VAL':
                try: return float(args[0])
                except: return 0.0
            elif name in {'CHR', 'CHR$'}: return chr(int(args[0]))
            elif name == 'ASC': return ord(str(args[0])[0]) if str(args[0]) else 0
            elif name in {'LEFT', 'LEFT$'}: return str(args[0])[:int(args[1])]
            elif name in {'RIGHT', 'RIGHT$'}:
                l = int(args[1])
                return str(args[0])[-l:] if l > 0 else ""
            elif name in {'MID', 'MID$'}:
                s = str(args[0]); start = int(args[1]) - 1
                if len(args) == 3: return s[start:start+int(args[2])]
                return s[start:]
            elif name in {'UPPER', 'UPPER$'}: return str(args[0]).upper()
            elif name in {'LOWER', 'LOWER$'}: return str(args[0]).lower()
            elif name == 'POINT':
                if len(args) == 2:
                    x, y = int(args[0]) - 1, int(args[1]) - 1
                    w, h, p = self.fb_state.get('w',0), self.fb_state.get('h',0), self.fb_state.get('p',[])
                    if 0 <= x < w and 0 <= y < h: return p[y][x]
                return 0
            elif name == 'SHELL':
                try:
                    val = str(args[0]); parts = val.strip().split()
                    if not parts or len(parts) > 2: return "ERROR: Command not allowed"
                    cmd, target = parts[0], parts[1] if len(parts) == 2 else "."
                    if cmd not in {"ls", "cat", "date", "uptime"}: return "ERROR"
                    if ".." in target: return "ERROR"
                    res = subprocess.run([cmd, target] if cmd in ("ls","cat") else [cmd], capture_output=True, text=True, timeout=2)
                    return res.stdout[:4096]
                except: return "ERROR"
            
            var_name = name.replace('$', '_STR')
            if var_name in self.vars and isinstance(self.vars[var_name], dict):
                idx = ",".join(str(self._ni(a)) for a in args)
                return self.vars[var_name].get(idx, 0)
            return 0
        
        var_name = name.replace('$', '_STR')
        val = self.vars.get(var_name, 0)
        return val if not isinstance(val, dict) else 0

    def assign(self, val):
        name = self.consume().upper().replace('$', '_STR')
        if self.peek() == '(':
            self.consume(); args = []
            while self.peek() != ')':
                args.append(self.parse_expr())
                if self.peek() == ',': self.consume()
            if self.peek() == ')': self.consume()
            if name not in self.vars or not isinstance(self.vars[name], dict): self.vars[name] = {}
            idx = ",".join(str(self._ni(a)) for a in args)
            self.vars[name][idx] = val
        else: self.vars[name] = val

def split_tokens(tokens, delim_type):
    res, curr, parens = [], [], 0
    for t in tokens:
        if t == '(': parens += 1
        elif t == ')': parens -= 1
        if t.type == delim_type and parens == 0:
            if curr: res.append(curr); curr = []
        else: curr.append(t)
    if curr: res.append(curr)
    return res

class TinyBasicEngine:
    def __init__(self, source_code, start_pc=0, vars=None, call_stack=None, for_stack=None, fb_state=None, data_ptr=0, next_stmt_idx=0):
        self.lines = {}
        for line in source_code.splitlines():
            m = re.match(r'^(\d+)\s+(.+)$', line.strip())
            if m: self.lines[int(m.group(1))] = Tokenizer(m.group(2)).get_tokens()
        self.sorted_lines = sorted(self.lines.keys())
        self.variables = vars.copy() if vars else {}
        self.pc = start_pc
        self.stmt_idx = next_stmt_idx
        self.call_stack = call_stack.copy() if call_stack else []
        self.for_stack = for_stack.copy() if for_stack else []
        self.data_ptr = data_ptr
        self.fb_state = fb_state or {'w':0, 'h':0, 'p':[], 't':{}}
        self.output = [""]
        self.status = "RUNNING"
        self.input_var = ""
        self.jumped = False
        self.skip_rest_of_line = False
        self.current_stmt_str = ""
        self.clear_history = False
        self.data_list = []
        self._preparse_data()

    def _preparse_data(self):
        for lnum in self.sorted_lines:
            for st in split_tokens(self.lines[lnum], 'COLON'):
                if st and st[0].upper() == 'DATA':
                    for item_toks in split_tokens(st[1:], 'COMMA'):
                        if not item_toks: continue
                        it = item_toks[0]
                        if it.type == 'STRING': self.data_list.append(str(it).strip('"'))
                        elif it.type == 'NUMBER':
                            v = str(it); self.data_list.append(float(v) if '.' in v else int(v))
                        else: self.data_list.append(str(it))

    def eval_expr(self, toks):
        if not toks: return 0
        return Parser(toks, self.variables, self.fb_state).parse_expr()

    def run(self, max_exec=40000):
        exec_count = 0
        while self.pc < len(self.sorted_lines):
            exec_count += 1
            if exec_count > max_exec: self.output.append("Error: Execution limit exceeded"); self.status = "ERROR"; break
            self.skip_rest_of_line = False
            line_num = self.sorted_lines[self.pc]
            statements = split_tokens(self.lines[line_num], 'COLON')
            while self.stmt_idx < len(statements):
                st_toks = statements[self.stmt_idx]
                self.current_stmt_str = " ".join(str(t) for t in st_toks)
                self.run_stmt(st_toks)
                if self.status in ("INPUT", "WAIT", "BREAK", "STOP") or self.jumped or self.skip_rest_of_line: break
                self.stmt_idx += 1
            if self.status in ("INPUT", "WAIT", "BREAK", "STOP"): break
            if self.jumped: self.jumped = False
            else: self.pc += 1; self.stmt_idx = 0
        return self.get_result("FINISHED" if self.status == "RUNNING" else self.status)

    def run_stmt(self, toks):
        if not toks: return
        cmd = toks[0].upper()
        # print(f"TRACE: Executing {cmd} in line {self.sorted_lines[self.pc]} stmt {self.stmt_idx}")
        if cmd == "PRINT": self._do_print(toks[1:])
        elif cmd == "GOTO": self._do_goto(self.eval_expr(toks[1:]))
        elif cmd == "GOSUB": self._do_gosub(self.eval_expr(toks[1:]))
        elif cmd == "RETURN": self._do_return()
        elif cmd == "IF": self._do_if(toks)
        elif cmd == "FOR": self._do_for(toks)
        elif cmd == "NEXT": self._do_next(toks)
        elif cmd == "ON": self._do_on_goto(toks)
        elif cmd == "EXEC": self._do_exec(toks)
        elif cmd == "LET" or (len(toks) >= 2 and toks[1] == '='): self._do_let(toks)
        elif cmd == "DIM": self._do_dim(toks[1:])
        elif cmd == "READ": self._do_read(toks[1:])
        elif cmd == "RESTORE": self.data_ptr = 0
        elif cmd == "INPUT": self._do_input(toks)
        elif cmd == "SLEEP": time.sleep(max(0, self.eval_expr(toks[1:])) / 1000.0)
        elif cmd == "GRAPHICS": self._do_graphics(toks[1:])
        elif cmd == "PLOT": self._do_plot(toks[1:])
        elif cmd == "LINE": self._do_line(toks[1:])
        elif cmd == "CIRCLE": self._do_circle(toks[1:])
        elif cmd == "RECT": self._do_rect(toks[1:])
        elif cmd == "TEXT": self._do_text(toks[1:])
        elif cmd == "COLOR": pass
        elif cmd == "RENDER": self._do_render()
        elif cmd == "CLS": self.output.append(""); self.clear_history = True; self._clear_fb()
        elif cmd == "FILL": self._do_fill(toks[1:])
        elif cmd == "BREAK": self.status = "BREAK"; self.skip_rest_of_line = True
        elif cmd in ("END", "STOP"): self.status = "STOP"; self.pc = len(self.sorted_lines); self.skip_rest_of_line = True
        elif cmd == "REM": self.skip_rest_of_line = True
        else: self._do_let(toks)

    def _do_print(self, toks):
        if not toks: self.output.append(""); return
        trailing_semi = (toks[-1].type == 'SEMICOLON')
        trailing_comma = (toks[-1].type == 'COMMA')
        p = Parser(toks, self.variables, self.fb_state); printed_any = False
        while p.pos < len(toks):
            t = p.peek()
            if not t: break
            if t.type == 'SEMICOLON': p.consume(); continue
            if t.type == 'COMMA': p.consume(); cur = len(self.output[-1]); self.output[-1] += " " * (14 - (cur % 14)); continue
            if t.upper() == 'TAB' and p.pos+1 < len(toks) and toks[p.pos+1] == '(':
                p.consume(); p.consume(); n = int(p.parse_expr()); p.consume() if p.peek()==')' else 0
                cur = len(self.output[-1]); self.output[-1] += " " * max(0, n - cur - 1); continue
            val = p.parse_expr()
            if isinstance(val, float) and val.is_integer(): val = int(val)
            if printed_any: self.output[-1] += " "
            self.output[-1] += str(val); printed_any = True
        if trailing_semi: self.output[-1] += " "
        elif not trailing_comma: self.output.append("")

    def _do_goto(self, target):
        try:
            line = int(target)
            if line in self.sorted_lines: self.pc = self.sorted_lines.index(line); self.stmt_idx = 0; self.jumped = True; self.skip_rest_of_line = True
            else: self.output.append(f"Error: Line {target} not found"); self.status = "ERROR"; self.pc = len(self.sorted_lines)
        except: self.output.append(f"Error: Invalid GOTO target {target}"); self.status = "ERROR"

    def _do_gosub(self, target):
        self.call_stack.append((self.pc, self.stmt_idx + 1)); self._do_goto(target)

    def _do_return(self):
        if self.call_stack: self.pc, self.stmt_idx = self.call_stack.pop(); self.jumped = True; self.skip_rest_of_line = True
        else: self.output.append("Error: RETURN without GOSUB"); self.status = "ERROR"; self.pc = len(self.sorted_lines)

    def _do_if(self, toks):
        then_p = -1
        for i, t in enumerate(toks):
            if t.upper() == "THEN": then_p = i; break
        if then_p != -1 and self.eval_expr(toks[1:then_p]):
            rem = toks[then_p+1:]
            if rem and rem[0].type == 'NUMBER': self._do_goto(int(rem[0]))
            else: self.run_stmt(rem)
        else:
            self.skip_rest_of_line = True

    def _do_for(self, toks):
        eq, to = -1, -1
        for i, t in enumerate(toks):
            if t == '=': eq = i
            elif t.upper() == 'TO': to = i
        if eq != -1 and to != -1:
            var = toks[1:eq][0].upper().replace('$', '_STR'); start = self.eval_expr(toks[eq+1:to])
            step_p = -1
            for i, t in enumerate(toks):
                if i > to and t.upper() == 'STEP': step_p = i; break
            target = self.eval_expr(toks[to+1:step_p]) if step_p != -1 else self.eval_expr(toks[to+1:])
            step = self.eval_expr(toks[step_p+1:]) if step_p != -1 else 1.0
            self.variables[var] = start
            self.for_stack = [c for c in self.for_stack if c["var"] != var]
            self.for_stack.append({"var": var, "to": float(target), "step": float(step), "pc": self.pc, "stmt": self.stmt_idx + 1})

    def _do_next(self, toks):
        v = toks[1].upper().replace('$', '_STR') if len(toks) > 1 else (self.for_stack[-1]["var"] if self.for_stack else None)
        idx = -1
        for i in range(len(self.for_stack)-1, -1, -1):
            if self.for_stack[i]["var"] == v: idx = i; break
        if idx != -1:
            ctx = self.for_stack[idx]; self.variables[v] += ctx["step"]
            if (ctx["step"] >= 0 and self.variables[v] <= ctx["to"]) or (ctx["step"] < 0 and self.variables[v] >= ctx["to"]):
                self.pc = ctx["pc"]; self.stmt_idx = ctx["stmt"]; self.jumped = True; self.skip_rest_of_line = True
            else: self.for_stack.pop(idx)
        else: self.output.append("Error: NEXT without FOR"); self.status = "ERROR"; self.pc = len(self.sorted_lines)

    def _do_on_goto(self, toks):
        goto_p = -1
        for i, t in enumerate(toks):
            if t.upper() == "GOTO": goto_p = i; break
        if goto_p != -1:
            idx = int(self.eval_expr(toks[1:goto_p])) - 1
            targets = split_tokens(toks[goto_p+1:], 'COMMA')
            if 0 <= idx < len(targets): self._do_goto(self.eval_expr(targets[idx]))

    def _do_exec(self, toks):
        code = str(self.eval_expr(toks[1:]))
        if code:
            inner_toks = Tokenizer(code).get_tokens()
            for st in split_tokens(inner_toks, 'COLON'): self.run_stmt(st)

    def _do_let(self, toks):
        start = 1 if toks[0].upper() == "LET" else 0
        eq = -1
        for i, t in enumerate(toks[start:], start):
            if t == '=': eq = i; break
        if eq != -1: Parser(toks[start:eq], self.variables, self.fb_state).assign(self.eval_expr(toks[eq+1:]))

    def _do_dim(self, toks):
        for item in split_tokens(toks, 'COMMA'):
            if item: self.variables[item[0].upper().replace('$', '_STR')] = {}

    def _do_read(self, toks):
        for vt in split_tokens(toks, 'COMMA'):
            if self.data_ptr < len(self.data_list): Parser(vt, self.variables).assign(self.data_list[self.data_ptr]); self.data_ptr += 1
            else: self.output.append("Error: Out of DATA"); self.status = "ERROR"; self.pc = len(self.sorted_lines); break

    def _do_input(self, toks):
        vi = 1
        if len(toks) > 1 and toks[1].type == 'STRING':
            self.output[-1] += str(toks[1]).strip('"'); vi = 2
            if vi < len(toks) and (toks[vi] in (';', ',') or toks[vi].type in ('SEMICOLON', 'COMMA')): vi += 1
        if vi < len(toks): self.input_var = toks[vi].upper().replace('$', '_STR'); self.status = "INPUT"

    def _do_graphics(self, toks):
        args = split_tokens(toks, 'COMMA')
        if len(args) == 2:
            self.fb_state['w'] = int(self.eval_expr(args[0])); self.fb_state['h'] = int(self.eval_expr(args[1]))
            if self.fb_state['h'] % 2 != 0: self.fb_state['h'] += 1
            self.fb_state['p'] = [[0]*self.fb_state['w'] for _ in range(self.fb_state['h'])]; self.fb_state['t'] = {}

    def _do_plot(self, toks):
        args = split_tokens(toks, 'COMMA')
        if len(args) >= 2 and self.fb_state['w'] > 0:
            x, y = int(self.eval_expr(args[0]))-1, int(self.eval_expr(args[1]))-1
            v = 1 if len(args) < 3 else (1 if self.eval_expr(args[2]) else 0)
            if 0 <= x < self.fb_state['w'] and 0 <= y < self.fb_state['h']: self.fb_state['p'][y][x] = v

    def _do_line(self, toks):
        args = split_tokens(toks, 'COMMA')
        if len(args) >= 4 and self.fb_state['w'] > 0:
            x0, y0, x1, y1 = [int(self.eval_expr(a)) - 1 for a in args[:4]]
            v = 1 if len(args) < 5 else (1 if self.eval_expr(args[4]) else 0)
            dx, dy = abs(x1-x0), abs(y1-y0); sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1); err = dx-dy
            while True:
                if 0 <= x0 < self.fb_state['w'] and 0 <= y0 < self.fb_state['h']: self.fb_state['p'][y0][x0] = v
                if x0 == x1 and y0 == y1: break
                e2 = 2*err
                if e2 > -dy: err -= dy; x0 += sx
                if e2 < dx: err += dx; y0 += sy

    def _do_circle(self, toks):
        args = split_tokens(toks, 'COMMA')
        if len(args) >= 3 and self.fb_state['w'] > 0:
            cx, cy, r = [int(self.eval_expr(a)) for a in args[:3]]
            v = 1 if len(args) < 4 else (1 if self.eval_expr(args[3]) else 0)
            for y in range(cy-r, cy+r+1):
                for x in range(cx-r, cx+r+1):
                    if 0 <= x-1 < self.fb_state['w'] and 0 <= y-1 < self.fb_state['h']:
                        if (x-cx)**2 + (y-cy)**2 <= r**2: self.fb_state['p'][y-1][x-1] = v

    def _do_rect(self, toks):
        args = split_tokens(toks, 'COMMA')
        if len(args) >= 4 and self.fb_state['w'] > 0:
            x, y, w, h = [int(self.eval_expr(a)) for a in args[:4]]
            v = 1 if len(args) < 5 else (1 if self.eval_expr(args[4]) else 0)
            for ry in range(y, y+h):
                for rx in range(x, x+w):
                    if 0 <= rx-1 < self.fb_state['w'] and 0 <= ry-1 < self.fb_state['h']: self.fb_state['p'][ry-1][rx-1] = v

    def _do_text(self, toks):
        args = split_tokens(toks, 'COMMA')
        if len(args) >= 3:
            x, y, s = int(self.eval_expr(args[0]))-1, int(self.eval_expr(args[1]))-1, str(self.eval_expr(args[2]))
            self.fb_state['t'][f"{x},{y}"] = s

    def _do_render(self):
        w, h, p = self.fb_state['w'], self.fb_state['h'], self.fb_state['p']
        t_var = self.variables.get("fb_text_STR", {})
        if w > 0:
            res = ["+" + "-" * w + "+"]
            for r in range(0, h, 2):
                row = ["|"]
                for c in range(w):
                    tchar = t_var.get(f"{c},{r}")
                    if not tchar: tchar = t_var.get(f"{c},{r+1}")
                    if not tchar: tchar = self.fb_state['t'].get(f"{c},{r}")
                    if not tchar: tchar = self.fb_state['t'].get(f"{c},{r+1}")
                    if tchar is not None: row.append(str(tchar))
                    else:
                        top, bot = p[r][c], p[r+1][c]
                        row.append("█" if top and bot else "▀" if top else "▄" if bot else " ")
                row.append("|"); res.append("".join(row))
            self.output.append("\n".join(res + ["+" + "-" * w + "+"]))

    def _do_fill(self, toks):
        v = 1 if self.eval_expr(toks) else 0
        if self.fb_state['w'] > 0:
            self.fb_state['p'] = [[v]*self.fb_state['w'] for _ in range(self.fb_state['h'])]; self.fb_state['t'] = {}

    def _clear_fb(self):
        w, h = self.fb_state.get('w', 0), self.fb_state.get('h', 0)
        self.fb_state['p'] = [[0]*w for _ in range(h)] if w > 0 else []; self.fb_state['t'] = {}

    def get_result(self, status=None):
        if status: self.status = status
        lnum = self.sorted_lines[self.pc] if self.pc < len(self.sorted_lines) else 0
        return {
            "output": "\n".join(self.output), "status": self.status, "next_pc": self.pc, "variables": self.variables,
            "input_var": self.input_var, "clear_history": self.clear_history, "call_stack": self.call_stack, 
            "for_stack": self.for_stack, "fb_state": self.fb_state, "data_ptr": self.data_ptr,
            "next_stmt_idx": self.stmt_idx + 1 if self.status == "INPUT" else self.stmt_idx, 
            "current_stmt": self.current_stmt_str, "current_pc": lnum
        }

def execute_tiny_basic(source_code, start_pc=0, initial_variables=None, call_stack=None, for_stack=None, fb_state=None, data_ptr=0, step_mode=False, next_stmt_idx=0, input_var=None, input_value=None):
    if input_var and initial_variables:
        try: v = float(input_value)
        except: v = input_value
        initial_variables[input_var] = v
    engine = TinyBasicEngine(source_code, start_pc, initial_variables, call_stack, for_stack, fb_state, data_ptr, next_stmt_idx)
    return engine.run()
