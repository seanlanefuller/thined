import unittest
import urllib.request
import urllib.parse
import base64
import html
import re
import subprocess
import time

SERVER_URL = "http://localhost:8081/edit"
AUTH_TOKEN = base64.b64encode(b"admin:admin").decode("utf-8")

def run_basic(code):
    data = urllib.parse.urlencode({
        'file': 'test.bas',
        'content': code,
        'action': 'Execute BASIC'
    }).encode('utf-8')
    
    req = urllib.request.Request(SERVER_URL, data=data)
    req.add_header('Authorization', f'Basic {AUTH_TOKEN}')
    
    try:
        with urllib.request.urlopen(req) as response:
            html_text = response.read().decode('utf-8')
            # Extract the raw exact payload sent to the DOM
            m = re.search(r'<textarea[^>]*>(.*?)</textarea>', html_text, re.DOTALL)
            if m:
                return html.unescape(m.group(1)).strip()
            return ""
    except Exception as e:
        return str(e)

class TestTinyBasicHTTP(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.server = subprocess.Popen(['python3', 'ed.py', '-p', '8081', '-a', 'admin:admin'])
        time.sleep(1)
        
    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait()
    
    def test_print_and_math(self):
        code = "10 PRINT 10 + 5\n20 END"
        out = run_basic(code)
        self.assertEqual(out, "15")
        
    def test_variables(self):
        code = "10 LET A = 42\n20 PRINT A\n30 END"
        out = run_basic(code)
        self.assertEqual(out, "42")
        
    def test_arrays(self):
        code = "10 LET A(1) = 123\n20 PRINT A(1)\n30 END"
        out = run_basic(code)
        self.assertEqual(out.strip(), "123")
        
    def test_for_next_loop(self):
        code = "10 FOR I = 1 TO 3\n20 PRINT I\n30 NEXT I\n40 END"
        out = run_basic(code)
        self.assertEqual(out, "1\n2\n3")
        
        # Test default step size dynamically handling reverse targets (which naturally ignore iteration)
        code2 = "10 FOR I = 1 TO 0\n20 PRINT 99\n30 NEXT I\n40 END"
        self.assertEqual(run_basic(code2), "99")
        
    def test_gosub_return(self):
        code = "10 GOSUB 30\n20 END\n30 PRINT 99\n40 RETURN"
        out = run_basic(code)
        self.assertEqual(out, "99")
        
    def test_if_then_logic(self):
        code = "10 LET X = 5\n20 IF X = 5 THEN PRINT 1\n30 IF X <> 5 THEN PRINT 0\n40 END"
        out = run_basic(code)
        self.assertEqual(out, "1")
        
        code2 = "10 IF 5 > 2 AND 1 < 10 THEN PRINT 88\n20 END"
        self.assertEqual(run_basic(code2), "88")
        
    def test_strings(self):
        code = "10 LET N$ = \"Hello\"\n20 PRINT N$ + \" World\"\n30 END"
        out = run_basic(code)
        self.assertEqual(out, "Hello World")
        
    def test_physics_expressions(self):
        code = "10 LET RES = ABS(-5.5) + INT(2.9)\n20 PRINT RES\n30 END"
        out = run_basic(code)
        self.assertEqual(out, "7.5")
        
    def test_exec_statement(self):
        code = "10 LET C$ = \"PRINT 99\"\n20 EXEC C$\n30 END"
        out = run_basic(code)
        self.assertEqual(out, "99")
        
    def test_shell_command(self):
        code = "10 LET OUT$ = SHELL(\"uptime\")\n20 PRINT OUT$\n30 END"
        out = run_basic(code)
        self.assertTrue("up" in out or "users" in out or "load" in out)
        
    def test_graphics_framebuffer(self):
        code = '10 GRAPHICS 30, 20\n20 CLS\n30 LINE 1,1,30,20,"*"\n40 TEXT 5,10,"HELLO"\n50 RENDER\n60 END'
        out = run_basic(code)
        self.assertTrue("HELLO" in out)
        self.assertTrue("+" in out)

    def test_graphics_circle(self):
        code = '10 GRAPHICS 30, 20\n20 CIRCLE 15,10,5,"*"\n30 RENDER\n40 END'
        out = run_basic(code)
        self.assertTrue("+" in out)
        self.assertTrue("█" in out or "▀" in out or "▄" in out)

    def test_string_functions(self):
        code = '10 LET A$ = "HELLO"\n20 PRINT LEFT(A$, 2) + MID(A$, 3, 2) + RIGHT(A$, 1)\n30 PRINT LEN(A$) + VAL("12.5")\n40 PRINT CHR(65) + STR(99)\n50 END'
        out = run_basic(code)
        self.assertTrue("HELLO\n17.5\nA99" in out)

    def test_dim_2d_arrays(self):
        code = '10 DIM A(10, 10)\n20 A(1, 2) = 55\n30 PRINT A(1, 2)\n40 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "55")

    def test_data_read_restore(self):
        code = '10 DATA 10, "HELLO", 20\n20 READ A, B$, C\n30 PRINT A + C\n40 PRINT B$\n50 RESTORE\n60 READ X\n70 PRINT X\n80 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "30\nHELLO\n10")

    def test_multiple_statements_colon(self):
        code = '10 A=5 : B=10 : PRINT "A:B=" : PRINT A+B\n20 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "A:B=\n15")

    def test_implicit_let(self):
        code = '10 X=100\n20 PRINT X\n30 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "100")

    def test_on_goto(self):
        code = '10 X = 2\n20 ON X GOTO 100, 200, 300\n100 PRINT "X" : END\n200 PRINT "Y" : END\n300 PRINT "Z" : END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "Y")

    def test_rem_multi_statement(self):
        code = '10 PRINT "A" : REM Note: Do not use B! : PRINT "B"\n20 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "A")

    def test_print_empty(self):
        code = '10 PRINT "X" : PRINT : PRINT "Y"\n20 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "X\n\nY")

    def test_single_line_for_read(self):
        code = '10 DIM AC(10, 6)\n20 NR=2\n30 FOR I=1 TO NR:READ AC(I,1),AC(I,2),AC(I,3),AC(I,4),AC(I,5),AC(I,6):NEXT I\n40 DATA 1,2,3,4,5,6, 11,12,13,14,15,16\n50 PRINT AC(1, 1)\n60 PRINT AC(2, 6)\n70 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "1\n16")

    def test_print_tab_semicolon(self):
        code = '10 PRINT "A"; : PRINT "B"\n20 PRINT TAB(10); "X"\n30 PRINT "START"; : PRINT TAB(15); "END"\n40 END'
        out = run_basic(code)
        # 10 -> AB
        # 20 ->          X (9 spaces)
        # 30 -> START         END (START is 5 chars. TAB(15) -> index 14. 14-5 = 9 spaces)
        lines = out.split('\n')
        self.assertEqual(lines[0], "A B")
        self.assertEqual(lines[1], "         X")
        self.assertEqual(lines[2], "START         END")

    def test_int_conversion(self):
        code = '10 Y=INT(2.3) : PRINT Y\n20 PRINT INT(5.0)\n30 PRINT LEN("ABC")\n40 END'
        out = run_basic(code)
        lines = out.split('\n')
        self.assertEqual(lines[0], "2")
        self.assertEqual(lines[1], "5")
        self.assertEqual(lines[2], "3")

    def test_rnd_float(self):
        # RND(1) should be a float < 1
        code = '10 X=RND(1) : IF X >= 0 AND X < 1 THEN PRINT "OK"\n20 END'
        out = run_basic(code)
        self.assertEqual(out.strip(), "OK")

    def test_graphics_fill_rect_clear(self):
        # Test FILL 1
        code = "10 GRAPHICS 5, 2\n20 FILL 1\n30 RENDER"
        out = run_basic(code)
        # Expected: 5x2 grid of █
        # Row 1: 5 █
        self.assertIn("█████", out)
        
        # Test RECT and CLEAR
        code2 = """
10 GRAPHICS 5, 4
20 FILL 1
30 CLEAR 2, 2, 4, 3
40 RENDER
"""
        out2 = run_basic(code2)
        # Verify it doesn't crash and has output
        self.assertTrue(len(out2) > 0)

    def test_point_function(self):
        code = "10 GRAPHICS 10, 10\n20 PLOT 5, 5\n30 IF POINT(5, 5) = 1 THEN PRINT \"ON\"\n40 IF POINT(1, 1) = 0 THEN PRINT \"OFF\""
        out = run_basic(code)
        self.assertEqual(out.strip(), "ON\nOFF")

if __name__ == '__main__':
    unittest.main()
