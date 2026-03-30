10 REM --- MARS LANDER SURVIVAL ---
20 PRINT "What is your commander name?"
30 INPUT N$
40 LET G$ = "Welcome aboard, Commander " + N$
50 PRINT G$
55 BREAK
56 CLS
60 LET FUEL = 100
70 LET ALTITUDE = 100
80 LET GRAVITY = 10
90 PRINT "Approaching the Martian surface!"
100 IF ALTITUDE <= 0 THEN 220
110 PRINT "-------"
120 PRINT "Altitude:"
130 PRINT ALTITUDE
140 PRINT "Remaining fuel:"
150 PRINT FUEL
160 PRINT "Burn rockets (0 to 20):"
170 INPUT BURN
180 IF BURN > FUEL THEN LET BURN = FUEL
190 LET FUEL = FUEL - BURN
200 LET ALTITUDE = ALTITUDE - (BURN * 2) + GRAVITY
210 GOTO 100
220 PRINT "You have reached the surface!"
230 IF BURN > 5 THEN 260
240 PRINT "A perfect, soft landing. You survive!"
250 GOTO 290
260 PRINT "You came in too fast and crashed!"
270 REM Uses trig functions just to prove they exist
280 LET CRATER_SIZE = COS(BURN) * 10
290 PRINT "End of orbital simulation."
300 PRINT "Pausing execution so you can review variables below..."
310 BREAK
320 END
