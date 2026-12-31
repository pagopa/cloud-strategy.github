# Coverage File Format

The script `check_coverage.py` reads this format. The example in `SKILL.md` follows it.
The file is Markdown in UTF-8. You can add free text, headings, and table columns.

## Sources

- One coverage file covers one source file. An attachment in a separate file is another
  source, with its own coverage file.
- The script reads only Markdown. For another format, save a Markdown copy. Make each
  title of the source a heading with `#`, check that no part was lost, and use the line
  numbers of the copy. If you cannot make a copy, write the page or the clause in place
  of the line, and report that the script did not run.

## Headings

- Repeat each source heading with the same words and letter case. The level can differ.
- If the source repeats a title, repeat it the same number of times, in the same order.
  When one is missing, the script reports the last one of the source.
- If the source has visible text before its first heading, or no heading, add a section
  with the title `Before the first heading`. Front matter and HTML comments are not
  visible text.
- Lines in fenced code, HTML comments, and front matter are not headings.
  Lines with `#` in an HTML `<pre>` block count as headings: repeat them.
- The script does not see HTML headings, or headings inside a quotation or on the line of
  a list marker. Make them Markdown headings in a copy, and use the copy.
- A section goes from its heading to the next heading of any level. If it has no text of
  its own and its title asks nothing, leave it empty. If the title asks something, add a
  row with the line of the heading.
- Each other section has exactly one of these: a table with at least one row, or a line
  that starts with `n/a:` or `n/a.` and gives a reason.
- Do not put coverage rows under a heading that the source does not have.

## Coverage Table

The columns `ID`, `Line`, `Practice`, `State`, and `Destination` are required.

| Column | Rule |
| --- | --- |
| `ID` | Letters, then digits, such as `A1` or `REQ-12`. Unique in the file |
| `Line` | One line number of the source, inside the section and not an empty line. The heading line is allowed |
| `Practice` | One practice. Two practices of the same paragraph are two rows, also with the same line |
| `State` | `present`, `partial`, `missing`, `to verify`, `other`, or `n/a` |
| `Destination` | Never empty: where the practice is, where it goes, who owns it, or why it does not apply |

Write a `|` inside a cell as `\|`. Each row has the same number of cells as its header.

## Proof Table

Put a table with the columns `ID` and `Proof` under a heading that the source does not
have, such as `Evidence`.

- Each `present` or `partial` row has exactly one proof row. For `partial`, it proves the
  part that the target says. A row in another state can have one.
- A proof is a file and a line: `` `guide.md` 38 `` or `guide.md:38`. One cell can have
  more than one place.

## Script Output

Each problem is one line, `<file>:<line>: <code>: <message>`. The last line counts the
headings, the rows, the states, and the problems. Rows in state `to verify` do not fail:
read their count and declare them.
