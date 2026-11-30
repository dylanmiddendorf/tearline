# Tables

A table's mark goes on its own line directly above the table.

## Basic

```````````````````````````````` example
(U)
| Name | Value |
| ---- | ----- |
| a_b  | 50%   |
.
\begin{datatable}[{\portionmark{U}}]
\begin{tabular}[t]{l l}
\toprule
\thead{Name} & \thead{Value} \\
\midrule
a\_b & 50\% \\
\bottomrule
\end{tabular}
\end{datatable}
````````````````````````````````

## Alignment

```````````````````````````````` example
(U)
| Left | Center | Right |
| :--- | :----: | ----: |
| 1    | 2      | 3     |
.
\begin{datatable}[{\portionmark{U}}]
\begin{tabular}[t]{l c r}
\toprule
\thead{Left} & \thead{Center} & \thead{Right} \\
\midrule
1 & 2 & 3 \\
\bottomrule
\end{tabular}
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
\begin{datatable}[{\portionmark{U}}]
\begin{tabular}[t]{l l}
\toprule
\thead{Item} & \thead{Note} \\
\midrule
a & x\footnotemark{}\savenotemark{1} \\
\bottomrule
\end{tabular}
\end{datatable}
\addtocounter{footnote}{-1}
\stepcounter{footnote}\footnotetext{\portionmark{U}Explained.}
````````````````````````````````
