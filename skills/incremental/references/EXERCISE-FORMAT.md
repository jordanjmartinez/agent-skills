# User-led exercises

Use a descriptive title and briefly state what the learner will build.

## Implementation instructions

Group related changes under descriptive headings. Number the steps in the
order the learner should perform them. Start each step with a direct action
verb such as create, call, store, add, or check.

Give each step one independently placeable edit. Use separate steps to
create a file and add its first import, to add a subcommand and register one
of its arguments, and to open a control-flow block and add a statement
inside it. Treat a call, its arguments, and assigning its result as one edit.

Name the file and enclosing function or block. Specify the indentation or
nearby statement when it determines placement. Give the exact function or
method and the variable it is called on, the arguments and their values,
and the name that receives the result when later steps use it. Use clear,
natural language and spell out what to change.

Before sending, split any step that still asks for two separate edits.
Check that every name comes from the current code or an earlier step, and
that each call matches the imports and function signature at that point.

Leave the complete implementation to the learner. Explain concepts when
requested. Omit manual verification scripts, test commands, and expected
output from the implementation instructions. Run verification after the
learner submits their implementation.

### Example — Set up the inventory parser and find command

Add argument parsing and a `find` branch inside `main` in
`vpn_inventory_cli.py`. The file already imports `argparse` and `json`.
It imports `find_endpoints` from `vpn_inventory_db`.

#### Set up the parser

1. Call `argparse.ArgumentParser` inside `main` with `description` set to
   `"VPN inventory"`. Store the result in `parser`.
2. Add `--database` using `parser.add_argument` with `required` set to `True`.
3. Call `parser.add_subparsers` with `dest` set to `"command"` and `required`
   set to `True`. Store the result in `commands`.
4. Add the `find` subcommand using `commands.add_parser`. Store its parser
   in `find_parser`.
5. Add the positional argument `field` using `find_parser.add_argument`.
   Set `choices` to `hostname`, `client`, `gateway`, and `status`.
6. Add the positional argument `value` using `find_parser.add_argument`.
7. Call `parser.parse_args` after registering the arguments. Store the result
   in `args`.

#### Run the command

8. Add an `if` branch after parsing that checks whether `args.command` equals
   `"find"`.
9. Store the result of calling `find_endpoints` with `args.database`,
   `args.field`, and `args.value` in `rows` inside that branch.
10. Print the result of calling `json.dumps` with `rows` below the assignment,
    at the same indentation.
