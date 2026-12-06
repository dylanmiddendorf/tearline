# Code blocks

A fenced code block carries its mark in the info string as
`classification="(...)"`. Indented code blocks cannot carry a mark (TL001).

## Fenced code

```````````````````````````````` example
```classification="(U)"
x = {"a": 1}  # 100%
```
.
\begin{code}{U}
x = {"a": 1}  # 100%
\end{code}
````````````````````````````````

```````````````````````````````` example
```python classification="(S//NF)"
print("hi")
```
.
\begin{code}[Python]{S//NF}
print("hi")
\end{code}
````````````````````````````````

```````````````````````````````` example
~~~ classification="(U)"
tilde fence
~~~
.
\begin{code}{U}
tilde fence
\end{code}
````````````````````````````````

The language is the info string's first word, or its first class in
attribute braces, with its first letter capitalized. It is printed above
the code; a fence that names none prints "None".

```````````````````````````````` example
```{.sh classification="(U)"}
ls
```
.
\begin{code}[Sh]{U}
ls
\end{code}
````````````````````````````````

```````````````````````````````` example
```{classification="(U)"}
ls
```
.
\begin{code}{U}
ls
\end{code}
````````````````````````````````

A first line that opens with `[` stays code: the mark is a mandatory
argument, never an optional one.

```````````````````````````````` example
```classification="(U)"
[1, 2]
```
.
\begin{code}{U}
[1, 2]
\end{code}
````````````````````````````````
