# Thined: Tiny BASIC over HTTP Design Document

## 1. Overview
**Thined** is a retro-computing inspired web server that hosts a robust Tiny BASIC interpreter. It allows users to write and execute code within a standard web browser via a stateless HTTP architecture that persists execution state across requests.

## 2. Server Architecture
The server is built on Python's `http.server.BaseHTTPRequestHandler`.
- **Stateless Execution**: The server does not maintain long-lived execution state. Instead, it relies on client-side state bouncing.
- **State Persistence**: Full interpreter state (Program Counter `pc`, statements index `next_stmt_idx`, variables, call stacks, and framebuffer) is serialized into JSON and passed between server and client via hidden form fields.
- **Interactive Resumption**: Commands like `INPUT` halt execution, returning the current state to the browser. When the user provides input, the server rehydrates the `TinyBasicEngine` with the stored state and resumes from the exact statement index where it left off.
- **File Management**: Supports alphabetical file listing and secure deletion of `*.bas` files.

## 3. Tiny BASIC Engine
The core execution logic is encapsulated in the `TinyBasicEngine` class, which manages program flow and state.

### 3.1 Tokenization & Parsing
- **Tokenizer**: A regex-based lexer converts raw BASIC source into a stream of tokens, handling keywords, identifiers (including `$` suffixes), and operators.
- **Recursive Descent Parser**: A custom-built `Parser` class handles expression evaluation and variable assignment. This replaces the previous `ast.parse` dependency, providing a more secure and language-specific sandbox.
- **Statement Splitting**: Lines are partitioned into individual statements by splitting the token stream on `COLON` tokens, allowing for multiple commands per line (`A=5 : PRINT A`).

### 3.2 Execution Flow
- **Iterative Loop**: The engine runs an outer loop over line numbers and an inner loop over statements within a line.
- **Mid-Line Resumption**: By tracking `stmt_idx`, the engine can correctly resume execution after a blocking `INPUT` call, even if other statements follow on the same line.
- **Control Flow**: Supports standard branching (`GOTO`, `GOSUB/RETURN`), conditional logic (`IF...THEN`), and indexed jumps (`ON...GOTO`).

## 4. Double-Resolution Graphics
Thined features a unique "double-resolution" character-based framebuffer.
- **Framebuffer State**: A 2D bit-array stores pixel data, while a separate dictionary stores text strings at specific coordinates.
- **Drawing Primitives**: Includes `PLOT`, `LINE` (Bresenham's), `CIRCLE`, `RECT`, and `CLS`.
- **RENDER Command**: Converts the bit-array into Unicode "block" characters (`█`, `▀`, `▄`), effectively doubling the vertical resolution of the text output. It also overlays stored text strings onto the rendered graphics.
- **POINT Function**: Allows programs to read the current state of a pixel at `(x, y)`.

## 5. Built-in Functions & Extensions
- **Mathematics**: Full slate of `math` module bindings (`SIN`, `COS`, `TAN`, `SQRT`, `ABS`, `INT`).
- **String Manipulation**: Comprehensive suite including `LEFT$`, `MID$`, `RIGHT$`, `UPPER$`, `LOWER$`, `CHR$`, `ASC$`, `STR$`, `VAL$`, and `LEN`.
- **System Commands**:
    - **EXEC**: Procedurally executes BASIC code generated as a string.
    - **SHELL**: Executes a restricted subset of OS commands (`ls`, `cat`, etc.) with strict character filtering for security.

## 6. Security Model
- **Basic Auth**: Protects access to the editor.
- **Sandbox Environment**: The custom `Parser` restricts execution to handled BASIC operations, preventing arbitrary Python code injection.
- **Path Verification**: Strict path-safety logic prevents directory traversal.
- **Execution Limits**: A 40,000-statement limit prevents infinite loop hangs from consuming server resources.
