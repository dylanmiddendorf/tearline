# Math

Math is LaTeX between dollars: `$...$` inline, `$$...$$` on display.
The LaTeX is passed through verbatim.

## Inline

```````````````````````````````` example
(U) Energy is $E = mc^2$.
.
\portionmark{U}Energy is \(E = mc^2\).
````````````````````````````````

```````````````````````````````` example
(U) $x$ starts the line.
.
\portionmark{U}\(x\) starts the line.
````````````````````````````````

```````````````````````````````` example
- (U) Let $n \ge 1$.
.
\begin{itemize}
\item \portionmark{U}Let \(n \ge 1\).
\end{itemize}
````````````````````````````````

```````````````````````````````` example
# (U) The case $n = 0$
.
\section{\portionmark{U}The case \(n = 0\)}
````````````````````````````````

```````````````````````````````` example
(U)
| Term | Value |
| --- | --- |
| $\alpha$ | $0.05$ |
.
\begin{datatable}{U}{l l}{\thead{Term} & \thead{Value}}
\(\alpha\) & \(0.05\) \\
\end{datatable}
````````````````````````````````

## Not parsed as Markdown

```````````````````````````````` example
(U) $a_1 * b_2 * c$ and $\{x\}$ and $[a](b)$.
.
\portionmark{U}\(a_1 * b_2 * c\) and \(\{x\}\) and \([a](b)\).
````````````````````````````````

```````````````````````````````` example
(U) *$a + b$* and $a*b$ is *important*
.
\portionmark{U}\textit{\(a + b\)} and \(a*b\) is \textit{important}
````````````````````````````````

## Display

```````````````````````````````` example
(U) $$\int_0^1 x\,dx = \tfrac{1}{2}$$
.
\begin{portion}{U}
\[
\int_0^1 x\,dx = \tfrac{1}{2}
\]
\end{portion}
````````````````````````````````

```````````````````````````````` example
(U) $$
\begin{aligned}
a &= b \\
c &= d
\end{aligned}
$$
.
\begin{portion}{U}
\[
\begin{aligned}
a &= b \\
c &= d
\end{aligned}
\]
\end{portion}
````````````````````````````````

```````````````````````````````` example
- (U) $$x^2$$
.
\begin{itemize}
\item \begin{portion}{U}
\[
x^2
\]
\end{portion}
\end{itemize}
````````````````````````````````

```````````````````````````````` example
[^n]: (U) $$x^2$$

(U) See the note.[^n]
.
\portionmark{U}See the note.\footnote{\begin{portion}{U}
\[
x^2
\]
\end{portion}}\savenotemark{1}
````````````````````````````````

The portion mark may sit on its own line above.

```````````````````````````````` example
(U)
$$x$$
.
\begin{portion}{U}
\[
x
\]
\end{portion}
````````````````````````````````

```````````````````````````````` example
(U)
$$
x
$$
.
\begin{portion}{U}
\[
x
\]
\end{portion}
````````````````````````````````

```````````````````````````````` example
- (U)
  $$x$$
.
\begin{itemize}
\item \begin{portion}{U}
\[
x
\]
\end{portion}
\end{itemize}
````````````````````````````````

But not with a blank line between, nor a hard line break.

```````````````````````````````` example
(U)

$$x$$
.
.
TL001 3
````````````````````````````````

```````````````````````````````` example
(U)\
$$x$$
.
.
TL009 2
````````````````````````````````

## Display math needs a portion mark

```````````````````````````````` example
$$x$$
.
.
TL001 1
````````````````````````````````

## Display math must stand alone

Display math is a block, as an image is: nothing before it but a portion
mark, and nothing after it.

```````````````````````````````` example
(U) The sum $$x$$
.
.
TL009 1
````````````````````````````````

```````````````````````````````` example
(U) $$x$$ is the sum.
.
.
TL009 1
````````````````````````````````

```````````````````````````````` example
(U) The sum
$$
\sum_{k=1}^{n} k
$$
holds for every $n$.
.
.
TL009 2
````````````````````````````````

```````````````````````````````` example
(U) $$
a
$$
$$b$$
.
.
TL009 1
TL009 4
````````````````````````````````

```````````````````````````````` example
(U) $$a$$ $$b$$
.
.
TL009 1
TL009 1
````````````````````````````````

```````````````````````````````` example
# (U) $$x$$
.
.
TL009 1
````````````````````````````````

```````````````````````````````` example
(U) **$$x$$**
.
.
TL009 1
````````````````````````````````

```````````````````````````````` example
(U)
| Term |
| --- |
| $$x$$ |
.
.
TL009 4
````````````````````````````````

Inline math has no such rule.

```````````````````````````````` example
(U) $x$
.
\portionmark{U}\(x\)
````````````````````````````````

## Dollars that are not math

```````````````````````````````` example
(U) It costs $5 and $10.
.
\portionmark{U}It costs \$5 and \$10.
````````````````````````````````

```````````````````````````````` example
(U) Between $5-$10.
.
\portionmark{U}Between \$5-\$10.
````````````````````````````````

```````````````````````````````` example
(U) A lone $ sign.
.
\portionmark{U}A lone \$ sign.
````````````````````````````````

```````````````````````````````` example
(U) Spaces inside: $ x $.
.
\portionmark{U}Spaces inside: \$ x \$.
````````````````````````````````

```````````````````````````````` example
(U) Escaped: \$x\$.
.
\portionmark{U}Escaped: \$x\$.
````````````````````````````````

```````````````````````````````` example
(U) Escaped opener \$a$ then $b$.
.
\portionmark{U}Escaped opener \$a\$ then \(b\).
````````````````````````````````

```````````````````````````````` example
(U) An escaped dollar inside: $\$5$.
.
\portionmark{U}An escaped dollar inside: \(\$5\).
````````````````````````````````

## Code spans win

```````````````````````````````` example
(U) Run `echo $HOME $PATH`.
.
\portionmark{U}Run \texttt{echo \$HOME \$PATH}.
````````````````````````````````

```````````````````````````````` example
```sh classification="(U)"
echo $x$
```
.
\begin{code}[Sh]{U}
echo $x$
\end{code}
````````````````````````````````
