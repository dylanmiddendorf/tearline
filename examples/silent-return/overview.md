# (U) Overview

(TEST) **Silent Return** (`silent-return`) is a command-line
program that does nothing and succeeds. Use it as a placeholder or test fixture
wherever the only requirement is that a command completes successfully.

## (U) Behavior

(TEST) Every run of Silent Return follows the **Silent Return
contract**. Silent Return:

* (TEST) Ignores its input.
* (TEST) Performs no externally visible work.
* (TEST) Writes nothing to standard output (`stdout`) or standard
  error (`stderr`), not even a newline.
* (TEST) Exits with status `0`[^1].

(TEST) The following diagram shows the flow of data through
Silent Return.

(TEST) ![Silent Return data flow](figures/data-flow.pdf)

> (TEST) Silence is part of the interface. Silent Return prints no
> confirmation message; callers determine success from the exit status alone.

## (TEST) When to use Silent Return

(U) Typical uses include:

* (TEST) Replacing an optional external command during testing,
  so that the caller's success path runs.
* (TEST) Holding the place of a build step whose work is
  intentionally omitted.
* (TEST) Testing how a process launcher, supervisor, or
  orchestration system handles a command that exits successfully without
  output.

(TEST) Use Silent Return only when the calling workflow does not
depend on the output or side effects of the command it replaces.

[^1]: (TEST) A successful exit means only that Silent
    Return itself completed. It does not mean that the replaced command's work
    was performed.
