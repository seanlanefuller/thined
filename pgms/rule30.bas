10 REM --- RULE 30 ASCII FRACTAL ---
20 CLS
30 PRINT "Generating 1D Cellular Automaton..."
40 LET WIDTH = 61
50 LET STEPS = 30
60 REM Initialize the first generation array
70   FOR I = 1 TO WIDTH
80 LET A(I) = 0
90 NEXT I
100 LET START = INT(WIDTH / 2) + 1
110 LET A(START) = 1
120 REM Main generation loop
130 FOR T = 1 TO STEPS
140   LET ROW$ = ""
150   FOR I = 1 TO WIDTH
160     IF A(I) == 1 THEN LET ROW$ = ROW$ + "X"
170     IF A(I) == 0 THEN LET ROW$ = ROW$ + "."
180   NEXT I
190   PRINT ROW$
200   REM Compute next generation into B()
210   FOR I = 1 TO WIDTH
220     LET L = 0
230     LET R = 0
240     IF I > 1 THEN LET L = A(I - 1)
250     IF I < WIDTH THEN LET R = A(I + 1)
260     LET C = A(I)
270     REM Rule 30 logic computation
280     LET VAL = L * 4 + C * 2 + R
290     LET N = 0
300     IF VAL == 1 THEN LET N = 1
310     IF VAL == 2 THEN LET N = 1
320     IF VAL == 3 THEN LET N = 1
330     IF VAL == 4 THEN LET N = 1
340     LET B(I) = N
350   NEXT I
360   REM Copy new generation back to main array
370   FOR I = 1 TO WIDTH
380     LET A(I) = B(I)
390   NEXT I
400 NEXT T
410 PRINT ""
420 PRINT "Fractal generation complete!"
430 END
