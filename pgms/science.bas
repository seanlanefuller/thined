10 REM --- SCIENTIFIC COMPUTATION SUITE ---
20 PRINT "1. Pendulum Period (seconds)"
30 PRINT "2. Projectile Range (meters)"
40 PRINT "Choose a physics calculator (1 or 2):"
50 INPUT OPTION
60 IF OPTION == 1 THEN 90
70 IF OPTION == 2 THEN 190
80 GOTO 300
90 REM --- PENDULUM ROUTING ---
100 PRINT "Enter pendulum length (L) in meters:"
110 INPUT L
120 LET PI = 3.14159
130 LET G = 9.81
140 LET T = 2 * PI * ((L / G) ^ 0.5)
150 PRINT "The period is:"
160 PRINT T
180 GOTO 300
190 REM --- PROJECTILE RANGE ---
200 PRINT "Enter initial velocity (V) in m/s:"
210 INPUT V
220 PRINT "Enter launch angle (A) in radians:"
230 INPUT ANGLE
240 LET G = 9.81
250 LET R = (V ^ 2) * SIN(2 * ANGLE) / G
260 PRINT "The flat projectile range is:"
270 PRINT R
280 BREAK
290 REM --- END ---
300 PRINT "Calculation complete!"
310 END
