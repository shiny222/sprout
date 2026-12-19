# Sprout 🌱

Sprout is a small interpreted programming language written in Python for a college project. It uses `let` to declare variables, `fn` to define functions, and curly braces to group statements.

The goal is to understand how a programming language works by following a program from source text to tokens, then to a syntax tree, and finally to its output.

## Run your first program

You'll need Python 3. The project has been tested with Python 3.13 and uses only the standard library.

If you're starting from GitHub, clone the project and enter its folder.

```sh
git clone https://github.com/shiny222/sprout.git
cd sprout
```

From the project folder, run the interpreter.

```sh
python interpreter.py
```

If your system uses `python3` or `py`, use that command in place of `python`.

The interpreter reads [start-point.sp](start-point.sp). The included program defines a function, calls it, and prints the result.

```text
fn add(a, b) {
    return a + b
}

let answer = add(2, 3)
print(answer)
```

You should see `5`. Try changing `add(2, 3)` to `add(10, 4)`, save the file, and run the same command again. You should now see `14`.

## Try a loop

To run your own code, replace the contents of `start-point.sp` and save it. Sprout currently reads this fixed filename from the folder where you run the command.

```text
let scores = [8, 9, 10]
let total = 0

for score in scores {
    total = total + score
}

if total >= 25 {
    print("Passed with", total, "points")
} else {
    print("Try again")
}
```

This prints `Passed with 27 points`. Change the last score from `10` to `5` to try the other branch.

Notice how `let total = 0` creates a variable and `total = total + score` updates it. Declaring the same name twice in one scope is an error.

## How Sprout works

You can run each stage separately on the same input file.

| Command | What you'll see |
| --- | --- |
| `python lexer.py` | Tokens with their kind, value, line, and column |
| `python parser.py` | An abstract syntax tree (AST) showing how the tokens fit together |
| `python interpreter.py` | The output of your Sprout program |

For example, try `print(2 + 3 * 4)`. The [lexer](lexer.py) uses the names defined in [tokens.py](tokens.py) to recognize `+` and `*` as `PLUS` and `MULTIPLY`. The [parser](parser.py) puts the multiplication inside the addition. The [interpreter](interpreter.py) evaluates that tree and prints `14`.

## Language notes

- Write one statement per line. Use braces for blocks and leave out semicolons.
- Use `#` for a line comment or `/* ... */` for a block comment.
- Values include integers, floats, strings, booleans (`true` and `false`), `null`, and lists. List indexes start at zero.
- Use `+` for numbers. To display text and numbers together, pass separate arguments to `print()`.
- Conditions must be booleans. Combine them with `and`, `or`, and `not`.
- Use `while` or `for ... in` for loops. Both support `break` and `continue`.
- Define functions at the top level. A `return` statement needs a value. A function that reaches its closing brace returns `null`.

The built-in functions are `print()`, `input()`, `len()`, `range()`, `str()`, `int()`, `float()`, and `type()`.

## Language guide

The v0.1 design draft includes more examples and a complete guessing game. Read it in [English](Sprout_Language_Prototype_v0.1.md) or [فارسی](Sprout_Language_Prototype_v0.1_FA.md).
