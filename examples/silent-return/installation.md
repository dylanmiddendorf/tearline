# (U) Installation

(TEST) Install `silent-return` in a directory on the calling
environment's `PATH`, or invoke it by its full path.

(TEST) Silent Return requires no configuration file.

## (U) Before you begin
 
(U) The commands in this chapter assume a POSIX-compatible shell and the
`install` utility.
 
(TEST) Obtain a `silent-return` executable built for the target
operating system and architecture, and run the installation commands from the
directory that contains it.

## (U) Per-user installation

1. (U) Create the destination directory and install the executable:

   ```{.sh classification="(TEST)"}
   mkdir -p "$HOME/.local/bin"
   install -m 0755 silent-return "$HOME/.local/bin/silent-return"
   ```

2. (U) If `$HOME/.local/bin` is not already on `PATH`, add it for the current
   shell:

   ```{.sh classification="(U)"}
   export PATH="$HOME/.local/bin:$PATH"
   ```

   (U) To make the change persistent, add the same line to your shell's startup
   file.

3. (TEST) Confirm that the shell resolves `silent-return` to the
   executable you installed:

   ```{.sh classification="(TEST)"}
   command -v silent-return
   ```
 
   (TEST) The command should print `$HOME/.local/bin/silent-return`,
   with `$HOME` expanded to your home directory. If it prints anything else,
   look for a conflicting alias, a shell function, or an earlier `PATH` entry
   before you continue.

## (U) System-wide installation
 
(TEST) To install `silent-return` for all users, follow the per-user
steps with `/usr/local/bin` in place of `$HOME/.local/bin`, and make sure
`/usr/local/bin` is on the calling environment's `PATH`. Writing to
`/usr/local/bin` usually requires administrative privileges.

## (U) Field Operations Platform installation

(TEST) The Field Operations Platform reserves `/opt/fops/bin` for approved
auxiliary executables used by its readiness framework.

(TEST) On this platform, install `silent-return` at
`/opt/fops/bin/silent-return` with mode `0755`. Use an account that is
authorized to write to `/opt/fops/bin`:

```{.sh classification="(TEST)"}
install -m 0755 silent-return /opt/fops/bin/silent-return
```

(TEST) The readiness framework relies on Silent Return's
standard interface: no output and successful completion.

## (U) Verify the installation

(TEST) Run the installed program, then print its exit status
immediately:
 
```{.console classification="(TEST)"}
silent-return
printf '%d\n' "$?"
```
 
(TEST) For a Field Operations Platform installation, replace the
first line with `/opt/fops/bin/silent-return`.
 
(TEST) Silent Return should produce no output, and `printf`
should print `0`. Any output from Silent Return, or any exit status other than
`0`, means that verification failed.
