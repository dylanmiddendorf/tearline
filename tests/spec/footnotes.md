# Footnotes

## Definitions

```````````````````````````````` example
(U) Claim.[^1]

[^1]: (U) Source.
.
\portionmark{U}Claim.\footnote{\portionmark{U}Source.}\savenotemark{1}
````````````````````````````````

## Repeated references

A second reference to the same footnote repeats its mark.

```````````````````````````````` example
(U) First[^a] and again[^a].

[^a]: (U) Shared note.
.
\portionmark{U}First\footnote{\portionmark{U}Shared note.}\savenotemark{1} and again\repeatnotemark{1}.
````````````````````````````````
