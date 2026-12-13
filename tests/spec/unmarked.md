# Unmarked

A report with no CAB, no CDIB, and no portion mark anywhere is unmarked: its
portions need no mark, and parentheses at the start of a portion are prose.
Marking is all or nothing, so a single mark makes the whole report marked;
that is tested at the report level.

## Paragraphs

```````````````````````````````` example unmarked
Hello *world*
.
Hello \textit{world}
````````````````````````````````

```````````````````````````````` example unmarked
(see below) the details
.
(see below) the details
````````````````````````````````

## Headings

```````````````````````````````` example unmarked
# Overview

Text
.
\section{Overview}

Text
````````````````````````````````

## Code

```````````````````````````````` example unmarked
```python
print(1)
```
.
\begin{code}[Python]{}
print(1)
\end{code}
````````````````````````````````

An indented code block cannot carry a mark, so it is allowed only here.

```````````````````````````````` example unmarked
Intro

    code here
.
Intro

\begin{code}{}
code here
\end{code}
````````````````````````````````

## Tables

```````````````````````````````` example unmarked
| A | B |
| - | - |
| 1 | 2 |
.
\begin{datatable}{}{l l}{\thead{A} & \thead{B}}
1 & 2 \\
\end{datatable}
````````````````````````````````

Prose in parentheses directly above a table stays a paragraph of its own.

```````````````````````````````` example unmarked
(see below)
| A | B |
| - | - |
| 1 | 2 |
.
(see below)

\begin{datatable}{}{l l}{\thead{A} & \thead{B}}
1 & 2 \\
\end{datatable}
````````````````````````````````

## Images

```````````````````````````````` example unmarked
![x](figures/a)
.
\begin{image}{}
\includegraphics{figures/a}
\end{image}
````````````````````````````````
