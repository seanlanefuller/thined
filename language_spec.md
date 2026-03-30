# Thined Tiny BASIC Language Specification

## 1. Syntax Overview
- **Line Numbers**: Every line must begin with a positive integer line number.
- **Case Insensitivity**: Keywords and variable names are case-insensitive (`PRINT` is the same as `print`).
- **Multi-statement Lines**: Statements on the same line are separated by a colon (`:`).
- **Comments**: Use the `REM` keyword for comments. Everything after `REM` on a line is ignored.

## 2. Data Types & Variables
- **Numbers**: Supports both integers and floating-point values (e.g., `10`, `3.14`).
- **Strings**: String literals are enclosed in double quotes (`"HELLO"`).
- **Variables**:
    - **Numeric**: Named with letters and numbers (e.g., `A`, `B1`, `COUNT`).
    - **String**: Suffix variables with `$` (e.g., `A$`, `NAME$`). Internally handled as `_STR`.
- **Arrays**:
    - Declared using `DIM NAME(size)` or `DIM NAME(rows, cols)`.
    - Access using parentheses: `A(5)`, `B(2, 3)`.
    - Arrays are dynamic dictionaries; non-existent elements default to `0`.

## 3. Operators
### 3.1 Arithmetic
- `+` (Addition / String Concatenation)
- `-` (Subtraction / Unary Minus)
- `*` (Multiplication)
- `/` (Division)
- `%` (Modulo)
- `^` (Exponentiation)

### 3.2 Relational
- `=` (Equal)
- `<>` or `!=` (Not Equal)
- `<` (Less Than)
- `>` (Greater Than)
- `<=` (Less Than or Equal)
- `>=` (Greater Than or Equal)

### 3.3 Logical
- `AND`, `OR`, `NOT`

## 4. Commands
- **LET**: Assigns a value to a variable. Prefix is optional (`LET A=5` or `A=5`).
- **PRINT**: Outputs text or expressions. Use `;` for no newline and `,` for tab spacing.
- **INPUT**: Prompts user for input. Supports optional prompt string (`INPUT "NAME?"; A$`).
- **GOTO**: Jumps to a specific line number.
- **GOSUB / RETURN**: Subroutine calls. `GOSUB` jumps to a line; `RETURN` returns to the statement after the call.
- **IF...THEN**: Conditional execution. If false, skips the remainder of the line.
- **FOR...TO...STEP / NEXT**: Loop control. Default step is `1.0`.
- **ON...GOTO**: Indexed jump (`ON X GOTO 100, 200, 300`).
- **DIM**: Declares an array variable.
- **DATA / READ / RESTORE**: Manages internal data lists.
- **END / STOP**: Terminates program execution.
- **EXEC**: Executes a BASIC string procedurally.
- **SLEEP**: Pauses execution for N milliseconds.
- **BREAK**: Halts execution for debugging; allows continuation.

## 5. Built-in Functions
### 5.1 Mathematics
- `SIN(x)`, `COS(x)`, `TAN(x)`, `SQRT(x)`, `ABS(x)`, `INT(x)`
- `RND()`: Random float from 0 to 1.
- `RND(N)`: Random integer from 1 to N.

### 5.2 String Manipulation
- `LEN(s$)`: Length of string.
- `LEFT$(s$, n)`, `RIGHT$(s$, n)`, `MID$(s$, start, len)`
- `UPPER$(s$)`, `LOWER$(s$)`
- `CHR$(n)`: Character from ASCII code.
- `ASC(s$)`: ASCII code of first character.
- `STR$(n)`: Convert number to string.
- `VAL(s$)`: Convert string to number.

### 5.3 System & Graphics
- `POINT(x, y)`: Returns 1 if pixel is set, 0 otherwise.
- `SHELL(cmd$)`: Executes a restricted set of OS commands (`ls`, `cat`, `date`, `uptime`).

## 6. Double-Resolution Graphics
### 6.1 State Management
- **GRAPHICS w, h**: Initializes a framebuffer of specified dimensions.
- **CLS**: Clears the bit-array and all text strings.
- **FILL [v]**: Fills the bit-array with 1 (set) or 0 (clear).
- **RENDER**: Converts the framebuffer into Unicode block characters and outputs to the console.

### 6.2 Drawing Primitives
- **PLOT x, y [, v]**: Sets/clears a pixel.
- **LINE x1, y1, x2, y2 [, v]**: Draws a line.
- **CIRCLE cx, cy, r [, v]**: Draws a circle.
- **RECT x, y, w, h [, v]**: Draws a rectangle.
- **TEXT x, y, s$**: Stores a string at the specified coordinates to be overlaid during `RENDER`.

*Note: All coordinates are 1-based. `v` defaults to 1 (set).*
