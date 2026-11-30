# Headings

Headings carry a portion mark like paragraphs. Levels 1–5 map to
`\section` through `\subparagraph`; level 6 is a diagnostic (TL004).

## ATX headings

```````````````````````````````` example
# (U) One
## (U) Two
### (U) Three
#### (U) Four
##### (U) Five
.
\section{\portionmark{U}One}

\subsection{\portionmark{U}Two}

\subsubsection{\portionmark{U}Three}

\paragraph{\portionmark{U}Four}

\subparagraph{\portionmark{U}Five}
````````````````````````````````

```````````````````````````````` example
## (U) Closed ##
.
\subsection{\portionmark{U}Closed}
````````````````````````````````

## Setext headings

```````````````````````````````` example
(U) One
=======

(U) Two
-------
.
\section{\portionmark{U}One}

\subsection{\portionmark{U}Two}
````````````````````````````````

## Too deep (TL004)

```````````````````````````````` example
###### (U) Six
.
.
TL004 1
````````````````````````````````

```````````````````````````````` example
# (U) One

###### (U) Six
.
.
TL004 3
````````````````````````````````

## Deepest supported level

```````````````````````````````` example
##### (U) Five
.
\subparagraph{\portionmark{U}Five}
````````````````````````````````
