# (U) Overview

(TS//SI-G//OC/NF/PR) **Silent Return** (`silent-return`) is a command-line
program that does nothing and succeeds. Use it as a placeholder or test fixture
wherever the only requirement is that a command completes successfully.

## (U) Behavior

(TS//SI-G//OC/NF/PR) Every run of Silent Return follows the **Silent Return
contract**. Silent Return:

* (TS//SI-G//OC/NF/PR) Ignores its input.
* (TS//SI-G//OC/NF/PR) Performs no externally visible work.
* (TS//SI-G//OC/NF/PR) Writes nothing to standard output (`stdout`) or standard
  error (`stderr`), not even a newline.
* (TS//SI-G//OC/NF/PR) Exits with status `0`[^1].

(TS//SI-G//OC/NF/PR) The following diagram shows the flow of data through
Silent Return.

(TS//SI-G//OC/NF/PR) ![Silent Return data flow](figures/data-flow.pdf)

> (TS//SI-G//OC/NF/PR) Silence is part of the interface. Silent Return prints no
> confirmation message; callers determine success from the exit status alone.

## (TS//SI-G//OC/NF) When to use Silent Return

(U) Typical uses include:

* (TS//SI-G//OC/NF/PR) Replacing an optional external command during testing,
  so that the caller's success path runs.
* (TS//SI-G//OC/NF/PR) Holding the place of a build step whose work is
  intentionally omitted.
* (TS//SI-G//OC/NF/PR) Testing how a process launcher, supervisor, or
  orchestration system handles a command that exits successfully without
  output.

(TS//SI-G//OC/NF/PR) Use Silent Return only when the calling workflow does not
depend on the output or side effects of the command it replaces.

[^1]: (TS//SI-G//OC/NF/PR) A successful exit means only that Silent
    Return itself completed. It does not mean that the replaced command's work
    was performed.
