import re
import os
import sys

# --- Language Mappings ---
KEYWORDS = {
    "awra": "def",           # function
    "beki": "class",         # class
    "charot": "if",          # if
    "chika": "elif",         # else-if
    "push": "else",          # else
    "hanash": "while",       # while loop
    "rampa": "for",          # for loop
    "boom": "break",         # break
    "kembot": "continue",    # continue
    "bongga": "return",      # return
    "carry": "import",       # import module
    "galing": "from",        # from module
    "aka": "as",             # alias
    "pak": "True",           # True
    "echos": "False",        # False
    "waley": "None",         # None
    "bet": "try",            # try
    "teka": "except",        # except
    "last na": "finally",    # finally
    "jowa": "with",          # with
    "ganern": "in",          # in
    "hindi": "not",          # not
    "at": "and",             # logical and
    "o": "or",               # logical or
    "talaga": "is",          # identity check
}

OPERATORS = {
    "addz": "+",
    "minusin": "-",
    "fudra": "*",
    "slash": "/",
    "whole slash": "//",
    "residuez": "%",
    "powera": "**",
    "lagay": "=",
    "chuvakeme": "==",
    "dinekla": "!=",
    "bonggels": ">",
    "lowkey": "<",
    "bonggels or equalz": ">=",
    "lowkey or equalz": "<="
}

BUILTINS = {
    "shoutout": "print",
    "tanong": "input",
    "haba": "len",
    "jowaStr": "str",
    "jowaInt": "int",
    "freny": "list",
    "chismis": "dict",
    "lakad": "range",
}

ALL_MAPPINGS = {**KEYWORDS, **OPERATORS, **BUILTINS}

# --- Helper: Convert braces to indentation ---
def brace_to_indent(code: str) -> str:
    indent = 0
    result = []
    inside_literal = False  # track if we're inside a dict or list literal

    for line in code.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        # Detect if line contains a dict literal start or end
        if "{" in stripped and not stripped.startswith("#"):
            if re.search(r'\w+\s*=\s*{', stripped) or re.search(r'\w+\.append\(\{', stripped):
                inside_literal = True

        # Handle closing braces
        while stripped.startswith("}") and not inside_literal:
            indent -= 1
            stripped = stripped[1:].strip()

        # Replace keywords/operators
        for k, v in ALL_MAPPINGS.items():
            pattern = r'\b' + re.escape(k) + r'\b'
            stripped = re.sub(pattern, v, stripped)

        # Variable declarations
        var_match = re.match(r'(num|str|list|map)\s+([a-zA-Z_]\w*)\s*=\s*(.*);?', stripped)
        if var_match:
            _, var_name, var_value = var_match.groups()
            stripped = f"{var_name} = {var_value}"

        # Remove trailing semicolon
        if stripped.endswith(";"):
            stripped = stripped[:-1]

        # Add indentation
        result.append("    " * indent + stripped)

        # Handle opening braces (code block)
        if stripped.endswith("{") and not inside_literal:
            result[-1] = result[-1][:-1].rstrip() + ":"
            indent += 1

        # Detect end of literal
        if inside_literal and "}" in stripped:
            inside_literal = False

    return "\n".join(result)

# --- Main Runner ---
def run_gaylingo(filename: str, save_py=True, execute=True):
    if not os.path.exists(filename):
        raise FileNotFoundError(f"{filename} not found")

    with open(filename, "r", encoding="utf-8") as f:
        code = f.read()

    python_code = brace_to_indent(code)

    # Automatically set BASE_DIR to the folder where the .gay file resides
    file_dir = os.path.dirname(os.path.abspath(filename))
    base_dir_line = f'BASE_DIR = r"{file_dir}"\n'
    python_code = base_dir_line + python_code  # prepend BASE_DIR

    # Save as .py for debugging
    if save_py:
        py_filename = os.path.splitext(filename)[0] + ".py"
        with open(py_filename, "w", encoding="utf-8") as py_file:
            py_file.write(python_code)
        print(f"✅ Translated Python file saved as: {py_filename}")

    if execute:
        # Add the file directory to sys.path so imports work
        if file_dir not in sys.path:
            sys.path.insert(0, file_dir)

        try:
            exec(python_code, {"__name__": "__main__"})
        except Exception as e:
            print("❌ Error while running code:", e)


# --- Run directly ---
if __name__ == "__main__":
    fname = input("🌈✨ Spill the tea, bestie! Which fabulous .gay file shall we slay today? (e.g., app/ui/new_ui.gay) 👑💖: ")
    run_gaylingo(fname)
