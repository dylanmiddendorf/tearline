# (U) Usage

## (U) Synopsis

```{classification="(TS//SI-G//OC/NF/PR)"}
silent-return [OPTIONS]
```

(TS//SI-G//OC/NF/PR) Silent Return takes no required arguments. With or without
options, it produces no output and exits with status `0`.

## (U) Options

(TS//SI-G//OC/NF/PR) The reference interface defines the following options for
demonstration only. None of them changes the behavior of Silent Return.

(TS//SI-G//OC/NF/PR)
| Option        | Short form |  Default | Description                                     |
| :------------ | :--------: | :------: | :---------------------------------------------- |
| `--quiet`     |    `-q`    |  enabled | Produce no output. Always in effect.            |
| `--help`      |    `-h`    | disabled | No effect. No help text is displayed.           |
| `--version`   |    `-V`    | disabled | No effect. No version information is displayed. |

(TS//SI-G//OC/NF/PR) The `--quiet` option is redundant, because Silent Return
never produces output. It exists so that configuration files can state the
intent explicitly, and to demonstrate option-table formatting.

(U) For example, the command
 
```{.bash classification="(TS//SI-G//OC/NF/PR)"}
silent-return --quiet
```

(U) is behaviorally equivalent to:

```{.bash classification="(TS//SI-G//OC/NF/PR)"}
silent-return
```

(U) Likewise, the command

```{.bash classification="(TS//SI-G//OC/NF/PR)"}
silent-return --version
```

(TS//SI-G//OC/NF/PR) remains silent.

## (U) Shell Examples

(TS//SI-G//OC/NF/PR) Use Silent Return wherever a command must succeed. In the
examples below, any output comes from another command, never from Silent Return.

### (U) Conditional execution

```{.bash classification="(TS//SI-G//OC/NF/PR)"}
if silent-return; then
    echo "The command succeeded."
fi
```
 
(U) Output:
 
```{classification="(TS//SI-G//OC/NF/PR)"}
The command succeeded.
```

(TS//SI-G//OC/NF/PR) Silent Return exits with status `0`, so the `then` branch
runs. The line is printed by `echo`.

### (U) Command chaining

```{.bash classification="(TS//SI-G//OC/NF/PR)"}
silent-return && printf 'next step\n'
```
 
(U) Output:
 
```{classification="(TS//SI-G//OC/NF/PR)"}
next step
```
 
(TS//SI-G//OC/NF/PR) The `&&` operator runs `printf` only if the preceding
command succeeds, and Silent Return always succeeds.

### (U) Repeated invocation

```{.bash classification="(TS//SI-G//OC/NF/PR)"}
for n in 1 2 3; do
    silent-return
done
```
 
(U) Output:
 
```{classification="(TS//SI-G//OC/NF/PR)"}
```
 
(TS//SI-G//OC/NF/PR) The loop runs Silent Return three times and prints nothing.

(TS//SI-G//OC/NF/PR) More generally, for any $n \ge 0$, the combined output
of $n$ consecutive invocations is the concatenation of $n$ empty strings,
which is itself empty:

(TS//SI-G//OC/NF/PR)
$$
\underbrace{\varepsilon \cdot \varepsilon \cdots \varepsilon}_{n\ \text{invocations}} = \varepsilon
$$

(U) where $\varepsilon$ denotes the empty string.
