# Thined: Tiny BASIC over HTTP

**Thined** is a retro-computing inspired web server that hosts a robust Tiny BASIC interpreter. It allows users to write and execute code within a standard web browser via a stateless HTTP architecture that persists execution state across requests.

## Features

-   **Stateless Execution**: Rely on client-side state bouncing for persistence.
-   **Full BASIC Interpreter**: Support for line numbers, variables (numeric and string), arrays, and subroutines.
-   **Double-Resolution Graphics**: Unique "double-resolution" character-based framebuffer using Unicode block characters (`█`, `▀`, `▄`).
-   **Interactive IDE**: Built-in web editor for writing and running BASIC programs.
-   **Security Sandboxing**: Recursive descent parser ensures safe execution without arbitrary Python access.
-   **System Integration**: Restricted `SHELL` access and mathematical bindings (`SIN`, `COS`, etc.).

## Getting Started

### Prerequisites

-   Python 3.x

### Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/seanlanefuller/thined.git
    cd thined
    ```

### Running the Editor

Start the Thined web editor using `ed.py`:

```bash
python3 ed.py --port 8088 --auth admin:admin
```

-   `--port`: The port to run the server on (default: 8088).
-   `--dir`: Root directory for editing files (default: current directory).
-   `--auth`: Basic Auth credentials in `user:password` format.

Open your browser to `http://localhost:8088` to start coding.

## Language Highlights

Thined supports a modern variant of Tiny BASIC:

-   **Graphics**: `PLOT`, `LINE`, `CIRCLE`, `RECT`, `CLS`, and `RENDER`.
-   **Strings**: `LEFT$`, `MID$`, `RIGHT$`, `UPPER$`, `LOWER$`, `CHR$`, `ASC$`, `STR$`, `VAL$`, and `LEN`.
-   **Control Flow**: `IF...THEN`, `FOR...NEXT`, `GOSUB/RETURN`, `ON...GOTO`.
-   **Arrays**: `DIM` for 1D and 2D arrays.

For full details, see [language_spec.md](language_spec.md).

## License

This project is licensed under the MIT License - see the [LICENSE.md](LICENSE.md) file for details.
