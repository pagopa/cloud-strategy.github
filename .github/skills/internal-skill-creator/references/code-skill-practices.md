# Six Practices For A Code Skill

A code skill guides an agent that writes or changes code. These practices give code
that an agent understands and can change safely. None of them is universal.

## Apply them to one skill at a time

1. For each practice, find the exact line of the target that asks for it. Mark the
   practice `yes`, `part`, `no`, or `does not fit`. It does not fit if the last column
   says so, or if normal tasks of the target never meet its problem. If the last column
   says `Keep a part`, use only that part.
2. Correct the wrong examples of the target first.
3. Add only what is `part` or `no`, in one or two sentences for each practice and in the
   words of the language. In Bash, for example, a valid state is an argument that is
   checked before the first write. For `part`, extend the existing line: a second line
   on the same subject is a duplicate.
4. Write this limit in the target once: the added rules apply to the code that the
   request changes, and the agent reports other work without doing it. A command name,
   an option, a configuration value, a file format, and an exported name are public
   interfaces: they stay unless the request names the change.
5. Before you finish, read each added line. Remove it if its practice does not fit, if it
   forbids something that the target permitted, or if another line already asks for the
   same thing under the same conditions.
6. In the final report, name each practice that does not fit and say why. Do not write
   it in the target, not even as a ban.
7. In the model runs, compare the old and the new version on the same tasks. Count the
   changes outside the request too, not only the new structure. If the new version is not
   better, keep the old one.

Never link or name this file in the target: each bundle must be self-contained.

## The practices

| # | Practice | What the skill asks | Limit |
| --- | --- | --- | --- |
| 1 | Correct example | Before you follow existing code, check that it does not skip a rule. If it does, find the other occurrences, correct the reference example, and block new copies. Try the new rule on one legitimate use | Keep a part if the task does not include the other places: use a correct example, report the bad one, and do not clean outside the scope |
| 2 | Deep module | The caller knows the data, the outcomes, and the guarantee. The module hides the order of the steps, the transaction, and the recovery. A small number of parameters is not the measure. Proof: change the inside, and no caller changes | Does not fit if the code has one caller and no hidden step. A new layer would only add names |
| 3 | Valid states | Three separate things. A type or one state field excludes impossible combinations. The boundary validates external input at runtime. A rule decides which transitions are allowed, and a refused transition leaves the state unchanged | Keep a part. Always keep the boundary validation. Drop the type part if the language or format has no useful types. Keep the transition rule only if the code of the target decides or performs state changes |
| 4 | Remove the old | Migrate the callers and repeat their tests. Search for remaining uses, also dynamic ones and external entry points. Delete the old path only when the search finds none. For a mechanical change, use a syntax-aware tool | Keep a part if the interface is public or published: deprecate it and keep it until the consumers move |
| 5 | Visible boundaries | Name the public interface, one allowed dependency, and one forbidden dependency. Two sides that must not import each other share only common types. A path can state a limit, such as `hot` for code that must not allocate memory | Keep a part. If the code is one file that calls no other, drop the dependencies: it can still have a public interface. If the repository already has a layout, follow it and do not impose a folder tree |
| 6 | Test that finds the defect | Name the defect. Use values next to the limit, such as 50 and 51. Compare the exact content: a count alone is not enough. The domain says if a value can appear more than once. Calculate the expected result without the code under test. Use the real path once | Does not fit if a native validator proves the property. Then do not write another test |

## Testing technique

`/internal-tdd` alone chooses the testing technique by risk. A code skill keeps only
the test decisions that depend on its language or framework, such as the test levels.
It may name a library that the test code imports, because that code is the subject of
the work.
