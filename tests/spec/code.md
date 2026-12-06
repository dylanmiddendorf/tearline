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
\begin{code}{S//NF}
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
