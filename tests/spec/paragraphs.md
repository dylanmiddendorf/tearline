# Paragraphs and other blocks

Every paragraph begins with its portion mark. The mark is removed from the
text and set with `\portionmark`.

## Paragraphs

```````````````````````````````` example
(U) Hello, world.
.
\portionmark{U}Hello, world.
````````````````````````````````

A mark may hold spaces, commas, `/` and `-`.

```````````````````````````````` example
(TS//SI-G//OC/NF) A classified paragraph.
.
\portionmark{TS//SI-G//OC/NF}A classified paragraph.
````````````````````````````````

```````````````````````````````` example
(U) First paragraph.

(U) Second paragraph.
.
\portionmark{U}First paragraph.

\portionmark{U}Second paragraph.
````````````````````````````````

## Line breaks

A soft break stays a newline; a hard break (backslash) is `\newline`.

```````````````````````````````` example
(U) One
two
.
\portionmark{U}One
two
````````````````````````````````

```````````````````````````````` example
(U) One\
two
.
\portionmark{U}One\newline
two
````````````````````````````````

## Special characters

LaTeX specials in text are escaped.

```````````````````````````````` example
(U) 50% of $5 & #1 a_b ~x^2 {y}
.
\portionmark{U}50\% of \$5 \& \#1 a\_b \textasciitilde{}x\^{}2 \{y\}
````````````````````````````````

## Block quotes

```````````````````````````````` example
> (U) Quoted.
.
\begin{quote}

\portionmark{U}Quoted.
\end{quote}
````````````````````````````````

## Lists

Each item's paragraph carries its own mark.

```````````````````````````````` example
* (U) Apples
* (U) Pears
.
\begin{itemize}
\item \portionmark{U}Apples
\item \portionmark{U}Pears
\end{itemize}
````````````````````````````````

```````````````````````````````` example
1. (U) First
2. (U) Second
.
\begin{enumerate}
\item \portionmark{U}First
\item \portionmark{U}Second
\end{enumerate}
````````````````````````````````

```````````````````````````````` example
3. (U) Third
4. (U) Fourth
.
\begin{enumerate}
\setcounter{enumi}{2}
\item \portionmark{U}Third
\item \portionmark{U}Fourth
\end{enumerate}
````````````````````````````````

## Thematic breaks

```````````````````````````````` example
(U) Above.

---

(U) Below.
.
\portionmark{U}Above.

{\color{hairline}\hrulefill}

\portionmark{U}Below.
````````````````````````````````
