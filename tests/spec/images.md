# Images

An image stands alone on its own line: nothing before it but a portion
mark, and nothing after it.

## Standalone

```````````````````````````````` example
(U) ![logo](logos/logo.pdf)
.
\begin{image}{U}
\includegraphics{logos/logo.pdf}
\end{image}
````````````````````````````````

```````````````````````````````` example
- (U) ![logo](logos/logo.pdf)
.
\begin{itemize}
\item \begin{image}{U}
\includegraphics{logos/logo.pdf}
\end{image}
\end{itemize}
````````````````````````````````

## Text after

```````````````````````````````` example
(U) ![logo](logos/logo.pdf) is our logo.
.
.
TL008 1
````````````````````````````````

## Text before

```````````````````````````````` example
(U) Our logo: ![logo](logos/logo.pdf)
.
.
TL008 1
````````````````````````````````

## Mark on another line

```````````````````````````````` example
(U)
![logo](logos/logo.pdf)
.
.
TL008 2
````````````````````````````````

## Later line of a paragraph

```````````````````````````````` example
(U) Our logo
follows.
![logo](logos/logo.pdf)
.
.
TL008 3
````````````````````````````````

## Two images

```````````````````````````````` example
(U) ![a](a.pdf) ![b](b.pdf)
.
.
TL008 1
TL008 1
````````````````````````````````

## Inside other markup

```````````````````````````````` example
(U) [![logo](logos/logo.pdf)](https://example.com)
.
.
TL008 1
````````````````````````````````

```````````````````````````````` example
# (U) ![logo](logos/logo.pdf)
.
.
TL008 1
````````````````````````````````

```````````````````````````````` example
(U)
| Logo |
| --- |
| ![logo](logos/logo.pdf) |
.
.
TL008 4
````````````````````````````````
