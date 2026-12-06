# Tables

A table's mark goes on its own line directly above the table.

## Basic

```````````````````````````````` example
(U)
| Name | Value |
| ---- | ----- |
| a_b  | 50%   |
.
\begin{datatable}{U}{l l}{\thead{Name} & \thead{Value}}
a\_b & 50\% \\
\end{datatable}
````````````````````````````````

## Alignment

```````````````````````````````` example
(U)
| Left | Center | Right |
| :--- | :----: | ----: |
| 1    | 2      | 3     |
.
\begin{datatable}{U}{l c r}{\thead{Left} & \thead{Center} & \thead{Right}}
1 & 2 & 3 \\
\end{datatable}
````````````````````````````````

## Footnotes in tables

Footnotes inside a table are set after it.

```````````````````````````````` example
(U)
| Item | Note |
| ---- | ---- |
| a    | x[^1] |

[^1]: (U) Explained.
.
\begin{datatable}{U}{l l}{\thead{Item} & \thead{Note}}
a & x\footnotemark{}\savenotemark{1} \\
\end{datatable}
\addtocounter{footnote}{-1}
\stepcounter{footnote}\footnotetext{\portionmark{U}Explained.}
````````````````````````````````
