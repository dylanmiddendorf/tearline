# Code blocks

A fenced code block carries its mark in the info string as
`classification="(...)"`. Indented code blocks cannot carry a mark (TL001).

## Fenced code

```````````````````````````````` example
```classification="(U)"
x = {"a": 1}  # 100%
```
.
\noindent\portionmark{U}\par
\begin{code}
x = {"a": 1}  # 100%
\end{code}
````````````````````````````````

```````````````````````````````` example
```python classification="(S//NF)"
print("hi")
```
.
\noindent\portionmark{S//NF}\par
\begin{code}
print("hi")
\end{code}
````````````````````````````````

```````````````````````````````` example
~~~ classification="(U)"
tilde fence
~~~
.
\noindent\portionmark{U}\par
\begin{code}
tilde fence
\end{code}
````````````````````````````````
