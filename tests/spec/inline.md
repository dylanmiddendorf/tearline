# Inline markup

## Emphasis

```````````````````````````````` example
(U) *em*, **strong**, ~~struck~~
.
\portionmark{U}\textit{em}, \textbf{strong}, \sout{struck}
````````````````````````````````

## Code spans

```````````````````````````````` example
(U) Run `rm -rf ~/a_b`.
.
\portionmark{U}Run \texttt{rm -rf \textasciitilde{}/a\_b}.
````````````````````````````````

## Links

```````````````````````````````` example
(U) See [the docs](<https://example.com/a b#top>).
.
\portionmark{U}See \href{https://example.com/a\%20b\#top}{the docs}.
````````````````````````````````

```````````````````````````````` example
(U) <https://example.com/100%>
.
\portionmark{U}\url{https://example.com/100\%}
````````````````````````````````

## Images

```````````````````````````````` example
(U) ![logo](logos/logo.pdf)
.
\portionmark{U}
\includegraphics{logos/logo.pdf}
````````````````````````````````

## Backslash escapes

```````````````````````````````` example
(U) \*not emphasis\*
.
\portionmark{U}*not emphasis*
````````````````````````````````
