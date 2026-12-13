# (U) Usage

## (U) Synopsis

```{classification="(TEST)"}
silent-return [OPTIONS]
```

(TEST) Silent Return takes no required arguments. With or without
options, it produces no output and exits with status `0`.

## (U) Options

(TEST) The reference interface defines the following options for
demonstration only. None of them changes the behavior of Silent Return.

(TEST)
| Option        | Short form |  Default | Description                                     |
| :------------ | :--------: | :------: | :---------------------------------------------- |
| `--quiet`     |    `-q`    |  enabled | Produce no output. Always in effect.            |
| `--help`      |    `-h`    | disabled | No effect. No help text is displayed.           |
| `--version`   |    `-V`    | disabled | No effect. No version information is displayed. |

(TEST) The `--quiet` option is redundant, because Silent Return
never produces output. It exists so that configuration files can state the
intent explicitly, and to demonstrate option-table formatting.

(U) For example, the command
 
```{.bash classification="(TEST)"}
silent-return --quiet
```

(U) is behaviorally equivalent to:

```{.bash classification="(TEST)"}
silent-return
```

(U) Likewise, the command

```{.bash classification="(TEST)"}
silent-return --version
```

(TEST) remains silent.

## (U) Shell Examples

(TEST) Use Silent Return wherever a command must succeed. In the
examples below, any output comes from another command, never from Silent Return.

### (U) Conditional execution

```{.bash classification="(TEST)"}
if silent-return; then
    echo "The command succeeded."
fi
```
 
(U) Output:
 
```{classification="(TEST)"}
The command succeeded.
```

(TEST) Silent Return exits with status `0`, so the `then` branch
runs. The line is printed by `echo`.

### (U) Command chaining

```{.bash classification="(TEST)"}
silent-return && printf 'next step\n'
```
 
(U) Output:
 
```{classification="(TEST)"}
next step
```
 
(TEST) The `&&` operator runs `printf` only if the preceding
command succeeds, and Silent Return always succeeds.

### (U) Repeated invocation

```{.bash classification="(TEST)"}
for n in 1 2 3; do
    silent-return
done
```
 
(U) Output:
 
```{classification="(TEST)"}
```
 
(TEST) The loop runs Silent Return three times and prints nothing.

(TEST) More generally, for any $n \ge 0$, the combined output
of $n$ consecutive invocations is the concatenation of $n$ empty strings,
which is itself empty:

(TEST)
$$
\underbrace{\varepsilon \cdot \varepsilon \cdots \varepsilon}_{n\ \text{invocations}} = \varepsilon
$$

(U) where $\varepsilon$ denotes the empty string.
