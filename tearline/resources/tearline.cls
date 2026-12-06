% Copyright 2026 Dylan Middendorf
% SPDX-License-Identifier: BSD-2-Clause

\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{tearline}[Tearline documentation theme]

\newcommand*{\tl@theme}{plain}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ExecuteOptions{letterpaper}
\ProcessOptions\relax
\LoadClass[11pt]{article}

\RequirePackage{keyval}

\RequirePackage{geometry}
\RequirePackage{fontspec}
\RequirePackage{unicode-math}
\RequirePackage[table]{xcolor}
\RequirePackage{array}
\RequirePackage{booktabs}
\RequirePackage{longtable}
\RequirePackage{graphicx}
\RequirePackage{etoolbox}
\RequirePackage{eso-pic}
\RequirePackage{transparent}
\RequirePackage{titlesec}
\RequirePackage{titletoc}
\RequirePackage{enumitem}
\RequirePackage{fancyhdr}
\RequirePackage{fvextra}
\RequirePackage{tcolorbox}
\tcbuselibrary{skins,breakable,hooks}
\RequirePackage{microtype}
\RequirePackage[normalem]{ulem}
\RequirePackage{hyperref}

% --- Fonts -------------------------------------------------------------------
\defaultfontfeatures[SourceSans3,SourceCodePro]{
  Extension      = .otf,
  UprightFont    = *-Regular,
  ItalicFont     = *-It,
  BoldFont       = *-Semibold,
  BoldItalicFont = *-SemiboldIt,
}

\setmainfont{SourceSans3}[Path = fonts/source-sans-3/]
\setsansfont{SourceSans3}[Path = fonts/source-sans-3/]
\setmonofont{SourceCodePro}[Path = fonts/source-code-pro/, Scale = MatchLowercase]
\setmathfont{latinmodern-math.otf}

\newfontfamily\markingfont{SourceSans3}[
  Path           = fonts/source-sans-3/,
  UprightFont    = *-Bold,
  ItalicFont     = *-Bold,
  BoldFont       = *-Bold,
  BoldItalicFont = *-Bold,
]

% ---- Palette ----------------------------------------------------------------
\definecolor{ink}{HTML}{14161A}       % body text, headings, all cover text
\definecolor{slate}{HTML}{333A44}     % portion marks, minor headings
\definecolor{stone}{HTML}{4B545F}     % folios, captions
\definecolor{hairline}{HTML}{8A94A0}  % table rules, quote bar, placeholder mark
\definecolor{mist}{HTML}{F4F5F7}      % code and callout fill
\definecolor{accent}{HTML}{2563C9}    % links, callout bar (the lockup's blue)
\definecolor{marking}{HTML}{D0021B}   % banner markings

\color{ink}

% --- Metadata -------------------------------------------------------

% #1: internal suffix (\tl@#1)
% #2: public setter name
\newcommand{\tl@field}[2]{%
  \expandafter\let\csname tl@#1\endcsname\@empty
  \expandafter\newcommand\csname #2\endcsname[1]{\@namedef{tl@#1}{##1}}%
}

% #1: block name
% #2: public setter name
\newcommand{\tl@block}[2]{%
  \expandafter\newif\csname iftl@#1\endcsname
  \expandafter\newcommand\csname #2\endcsname[1]{%
    \csname tl@#1true\endcsname
    \setkeys{tl@#1}{##1}%
  }%
}

% #1: block name
% #2: key name
% #3: internal suffix (\tl@#1@#3)
\newcommand{\tl@blockfield}[3]{%
  \expandafter\let\csname tl@#1@#3\endcsname\@empty
  \define@key{tl@#1}{#2}{\@namedef{tl@#1@#3}{##1}}%
}

\let\@title\@empty
\tl@field{program}{program}
\tl@field{documentnumber}{documentnumber}
\tl@field{classification}{classification}
\tl@field{version}{version}
\tl@field{companylogo}{companylogo}
\tl@field{programlogo}{programlogo}
\tl@field{watermark}{watermark}

\tl@block{cab}{cab}
\tl@blockfield{cab}{classified-by}{classifiedby}
\tl@blockfield{cab}{derived-from}{derivedfrom}
\tl@blockfield{cab}{declassify-on}{declassifyon}

\tl@block{cdib}{cdib}
\tl@blockfield{cdib}{component}{component}
\tl@blockfield{cdib}{office}{office}
\tl@blockfield{cdib}{category}{category}
\tl@blockfield{cdib}{distribution-control}{distributioncontrol}
\tl@blockfield{cdib}{poc}{poc}

\newcommand{\tl@ifcabempty}{%
  \ifboolexpr{ test {\ifdefempty{\tl@cab@classifiedby}}
           and test {\ifdefempty{\tl@cab@derivedfrom}}
           and test {\ifdefempty{\tl@cab@declassifyon}} }}

\newcommand{\tl@ifcdibempty}{%
  \ifboolexpr{ test {\ifdefempty{\tl@cdib@component}}
           and test {\ifdefempty{\tl@cdib@office}}
           and test {\ifdefempty{\tl@cdib@category}}
           and test {\ifdefempty{\tl@cdib@distributioncontrol}}
           and test {\ifdefempty{\tl@cdib@poc}} }}

% ---- Page ------------------------------------------------------------------
\geometry{
  top        = 1.0in,
  bottom     = 1.0in,
  hmargin    = 1.0in,
  headheight = 15pt,
  headsep    = 27.65pt,
  footskip   = 40.54pt,
}

\linespread{1.25}
\setlength{\parindent}{0pt}
\setlength{\parskip}{8pt plus 2pt minus 1pt}
\setlength{\emergencystretch}{1.5em}

\newcommand{\tl@ragged}{%
  \setlength{\rightskip}{0pt plus 2em}\setlength{\parfillskip}{0pt plus 1fil}}
\tl@ragged
\setlength{\@rightskip}{0pt plus 2em}
\AtEndPreamble{\tcbset{before upper app = {\tl@ragged}}}

\raggedbottom
\widowpenalty=10000
\clubpenalty=10000
\brokenpenalty=10000

% ---- Portion marks ----------------------------------------------------------
\newdimen\tl@marksize
\newcommand{\tl@mark}[1]{%
  {\tl@marksize=\f@size pt \tl@marksize=0.86\tl@marksize
   \markingfont\fontsize{\tl@marksize}{\f@baselineskip}\selectfont
   \color{slate}(#1)}}
\DeclareRobustCommand{\portionmark}[1]{%
  \leavevmode\tl@mark{#1}\hspace{0.3em}\ignorespaces}

% A block's mark sits outside it twice: above its top-left corner and below
% its bottom-right one, on every page the block runs onto. Each is part of the
% block's own box, so a page break cannot part them. Set at body size whatever
% the block's own size, so every block mark matches.
\newcommand{\tl@blockmark}[1]{\hbox{\normalfont\normalsize\tl@mark{#1}}}
\newlength{\tl@blockmarkskip}  % top mark's baseline to the block's top edge;
\setlength{\tl@blockmarkskip}{5pt}  % block's bottom edge to bottom mark's top

% Height and depth of a block mark: the parentheses, which every mark has.
\newlength{\tl@blockmarkht}
\newlength{\tl@blockmarkdp}
\AtBeginDocument{%
  \sbox\z@{\tl@blockmark{X}}%
  \setlength{\tl@blockmarkht}{\ht\z@}\setlength{\tl@blockmarkdp}{\dp\z@}}

\pdfstringdefDisableCommands{\def\portionmark#1{(#1) }}

\newcommand{\tl@banner}{%
  \ifdefempty{\tl@classification}{}{%
    {\markingfont\fontsize{13.5pt}{16.2pt}\selectfont\color{marking}\tl@classification}%
  }%
}

% Diagonal across every page, cover included. Foreground so code and callout
% fills cannot hide it; translucent so the text under it stays legible.
\newcommand{\tl@watermarkbox}{%
  \makebox(0,0){\rotatebox{52}{\resizebox{7in}{!}{%
    \markingfont\fontsize{110pt}{110pt}\selectfont
    \transparent{0.12}\color{marking}\tl@watermark}}}}

\AddToShipoutPictureFG{%
  \ifdefempty{\tl@watermark}{}{\AtPageCenter{\tl@watermarkbox}}}

\newcommand{\tl@folio}{%
  {\normalfont\normalsize\color{ink}\thepage}}

\fancypagestyle{tearline}{%
  \fancyhf{}
  \renewcommand{\headrulewidth}{0pt}
  \renewcommand{\footrulewidth}{0pt}
  \fancyhead[C]{\makebox[\textwidth]{\hss\tl@banner\hss}}
  \fancyfoot[C]{\makebox[\textwidth]{\hss\tl@banner\hss}\llap{\tl@folio}}}
\pagestyle{tearline}

% ---- Headings ---------------------------------------------------------------
\setcounter{secnumdepth}{5}
\setcounter{tocdepth}{2}

\titleformat{\section}
  {\sffamily\bfseries\fontsize{19pt}{23pt}\selectfont\color{ink}}
  {\thesection}{0.4em}{}
\titleformat{\subsection}
  {\sffamily\bfseries\fontsize{15pt}{19pt}\selectfont\color{ink}}
  {\thesubsection}{0.4em}{}
\titleformat{\subsubsection}
  {\sffamily\bfseries\fontsize{13pt}{17pt}\selectfont\color{stone}}
  {\thesubsubsection}{0.4em}{}
\titleformat{\paragraph}
  {\sffamily\bfseries\fontsize{11pt}{14pt}\selectfont\color{ink}}
  {\theparagraph}{0.4em}{}
\titleformat{\subparagraph}
  {\sffamily\fontsize{11pt}{14pt}\selectfont\color{stone}}
  {\thesubparagraph}{0.4em}{}

\titlespacing*{\section}      {0pt}{16pt plus 4pt minus 2pt}{4pt}
\titlespacing*{\subsection}   {0pt}{10pt plus 3pt minus 2pt}{0pt}
\titlespacing*{\subsubsection}{0pt}{8pt plus 2pt minus 2pt}{0pt}
\titlespacing*{\paragraph}    {0pt}{6pt plus 2pt minus 1pt}{0pt}
\titlespacing*{\subparagraph} {0pt}{4pt plus 2pt minus 1pt}{-3pt}

% ---- Footnotes ---------------------------------------------------------------
\setlength{\skip\footins}{24pt plus 6pt minus 4pt}
\setlength{\footnotesep}{11pt}
\renewcommand{\footnoterule}{\kern-3pt\hrule width 0.3\columnwidth height 0.5pt\kern 6pt}
\renewcommand{\@makefntext}[1]{%
  \linespread{1.05}\selectfont\noindent\hbox{\@makefnmark}\thinspace#1}

\DeclareRobustCommand{\savenotemark}[1]{%
  \expandafter\xdef\csname tl@note@#1\endcsname{\number\value{footnote}}}
\DeclareRobustCommand{\repeatnotemark}[1]{%
  \footnotemark[\csname tl@note@#1\endcsname]}

% ---- Contents ---------------------------------------------------------------
\renewcommand{\contentsname}{Contents}

\contentsmargin{18pt}
\newcommand{\tl@tocpage}{\rlap{\hb@xt@18pt{\hss\thecontentspage}}}
\newcommand{\tl@tocleader}{{\color{stone}\titlerule*[7pt]{.}}}

\titlecontents{section}[24pt]
  {\addvspace{15pt}\sffamily\bfseries\fontsize{11pt}{20pt}\selectfont\color{ink}}
  {\contentslabel[\thecontentslabel]{24pt}}{}
  {\hfill\tl@tocpage}
\titlecontents{subsection}[56pt]
  {\addvspace{0pt}\sffamily\fontsize{11pt}{20pt}\selectfont\color{ink}}
  {\contentslabel[\thecontentslabel]{32pt}}{}
  {\hspace{4pt}\tl@tocleader\tl@tocpage}

\renewcommand{\tableofcontents}{%
  \begingroup\setlength{\parskip}{0pt}%
  {\sffamily\bfseries\fontsize{17pt}{20pt}\selectfont\color{ink}\contentsname\par}%
  \vspace{6pt}%
  {\color{hairline!45}\hrule height 0.4pt}%
  \vspace{10pt}%
  \hypersetup{linkcolor=ink}\@starttoc{toc}\endgroup}

\newcommand{\makecontents}{\tableofcontents\clearpage}

% ---- Lists ------------------------------------------------------------------
\setlist{
  topsep       = 2pt,
  partopsep    = 0pt,
  itemsep      = 2pt,
  parsep       = 0pt,
  leftmargin   = 40pt,
  labelwidth   = 10pt,
  labelsep     = 12pt,
  align        = left,
}
\setlist[itemize]  {label = {\color{ink}\scalebox{1.3}{\textbullet}}}
\setlist[itemize,2]{label = {\color{ink}\textendash}}
\setlist[enumerate]{label = {\normalfont\color{ink}\arabic*.},
                    align = right, labelwidth = 16pt, labelsep = 8pt}
\setlist[enumerate,2]{label = {\normalfont\color{ink}\alph*.},
                      align = right, labelwidth = 16pt, labelsep = 8pt}
\setlist[description]{font = {\sffamily\bfseries\color{ink}}}

% ---- Blocks -----------------------------------------------------------------
% tl@portion={<mark>} puts a block's mark above its top-left corner and
% below its bottom-right one, in space the box reserves outside its frame.
% A breakable box does so on each of its pieces. Needs a skin that draws
% overlays.
\tcbset{
  tl@portion/.code = {\ifstrempty{#1}{}{\tcbset{tl@portion@mark={#1}}}},
  tl@portion@mark/.style = {
    enlarge top by = \dimexpr\tl@blockmarkskip+\ht\strutbox\relax,
    enlarge bottom by =
      \dimexpr\tl@blockmarkskip+\tl@blockmarkht+\tl@blockmarkdp\relax,
    overlay app = {%
      \node[anchor = base west, inner sep = 0pt]
        at ([yshift = \tl@blockmarkskip]frame.north west) {\tl@blockmark{#1}};
      \node[anchor = north east, inner sep = 0pt]
        at ([yshift = -\tl@blockmarkskip]frame.south east) {\tl@blockmark{#1}};},
    lines before break = 2,
  },
}

% #1: portion mark. A block that is not a box of its own: display math.
\newtcolorbox{portion}[1]{
  blank, parbox = false, beforeafter skip balanced = 8pt,
  tl@portion = {#1},
}

% #1: portion mark. An image, centred; the box is the image's width, so the
% mark sits on the image's own corner, as a table's does.
\newtcolorbox{image}[1]{
  blank, hbox, center, beforeafter skip balanced = 8pt,
  tl@portion = {#1},
}

% ---- Tables -----------------------------------------------------------------
\setlength{\arrayrulewidth}{0.4pt}
\renewcommand{\arraystretch}{1.25}
\arrayrulecolor{hairline}

\newcommand{\thead}[1]{\leavevmode{\sffamily\bfseries\color{ink}#1}}

\AtBeginEnvironment{tabular}{\setlength{\parskip}{0pt}}

\AtBeginEnvironment{table}{\sffamily\fontsize{10pt}{13pt}\selectfont}

% #1: portion mark
% #2: column spec
% #3: header row, without its \\
% Body rows follow, each ending in \\.
%
% A longtable on the page, so a long table breaks across pages with its
% header repeated, and its marks with it: above the top rule and below the
% bottom rule of every piece. A longtable cannot be boxed, so in a box (a
% footnote, a quotation) the table is a tabular, and does not break.
\newif\iftl@longtable
\newsavebox{\tl@tablebox}
\newenvironment{datatable}[3]
  {\par\addvspace{8pt}\setlength{\parskip}{0pt}%
   \def\tl@tablemarktext{#1}%
   \sffamily\fontsize{10pt}{13pt}\selectfont
   \ifinner\expandafter\@firstoftwo\else\expandafter\@secondoftwo\fi
     {\tl@longtablefalse
      \centering\begin{lrbox}{\tl@tablebox}%
      \begin{tabular}[t]{#2}\tl@tablemark{#1}\toprule#3\\\midrule}
     {\tl@longtabletrue
      \setlength{\LTpre}{0pt}\setlength{\LTpost}{0pt}%
      \begin{longtable}{#2}
        \tl@tablemark{#1}\toprule#3\\\midrule\endfirsthead
        \tl@tablemark{#1}\toprule#3\\\midrule\endhead
        \bottomrule\tl@tablefootmark{#1}\endfoot
        \bottomrule\tl@tablefootmark{#1}\endlastfoot}}
  {\iftl@longtable\expandafter\@firstoftwo\else\expandafter\@secondoftwo\fi
     {\end{longtable}}
     {\bottomrule\end{tabular}\end{lrbox}%
      \leavevmode\vtop{\copy\tl@tablebox\tl@boxfootmark{\tl@tablemarktext}}}%
   \par\addvspace{2pt}}

% The top mark as a row above the top rule; \rlap keeps it from widening the
% first column. In a longtable it is part of each head, which longtable
% keeps with the body row after it; a tabular is one box.
\newcommand{\tl@tablemark}[1]{%
  \ifstrempty{#1}{}{%
    \multicolumn{1}{@{}l}{\rlap{\tl@blockmark{#1}}}%
    \\[\dimexpr\tl@blockmarkskip-\arraystretch\dp\strutbox\relax]}}

% The bottom mark as a row below the bottom rule, across every column, its
% top \tl@blockmarkskip below the rule. Part of each foot of a longtable.
\newcommand{\tl@tablefootmark}[1]{%
  \ifstrempty{#1}{}{%
    \multicolumn{\LT@cols}{@{}r@{}}{%
      \raisebox{\dimexpr\arraystretch\ht\strutbox
                  -\tl@blockmarkskip-\tl@blockmarkht\relax}{\tl@blockmark{#1}}}%
    \\}}

% The bottom mark under a boxed tabular, flush with its right edge.
\newcommand{\tl@boxfootmark}[1]{%
  \ifstrempty{#1}{}{%
    \nointerlineskip\kern\tl@blockmarkskip
    \hbox to \wd\tl@tablebox{\hss\tl@blockmark{#1}}}}

% ---- Code -------------------------------------------------------------------
\newtcolorbox{tl@codeframe}[1]{
  enhanced, breakable,
  colback = mist, colframe = mist, boxrule = 0pt, arc = 6pt,
  left = 12pt, right = 12pt, top = 9pt, bottom = 9pt,
  beforeafter skip balanced = 8pt,  % plain after skip overlaps the next footnote
  tl@portion = {#1},
}

\DefineVerbatimEnvironment{tl@verb}{Verbatim}
  {fontsize = \small, breaklines, breakanywhere, vspace = 0pt}

% The fence's language, above the code, on the first piece only.
% The paragraph skip is zeroed so the gap is only the one below.
\newcommand{\tl@codelabel}[1]{%
  \setlength{\parskip}{0pt}%
  {\sffamily\small\color{stone}#1\par}\vspace{3pt}}

% #1: language, printed above the code; "None" when the fence names none.
% #2: portion mark. Mandatory: an optional one would take a first line
% of code that starts with "[".
\newenvironment{code}[2][None]
  {\VerbatimEnvironment\begin{tl@codeframe}{#2}\tl@codelabel{#1}\begin{tl@verb}}
  {\end{tl@verb}\end{tl@codeframe}}

% ---- Callouts ---------------------------------------------------------------
\newtcolorbox{callout}[2][accent]{
  enhanced, breakable,
  colback = mist, colframe = mist, boxrule = 0pt, arc = 0pt,
  borderline west = {2pt}{0pt}{#1},
  left = 12pt, right = 12pt, top = 8pt, bottom = 8pt,
  before skip = 10pt, after skip = 10pt,
  fontupper = \small,
  title = {#2}, coltitle = ink, fonttitle = \sffamily\bfseries\small,
  attach title to upper = {\par\vspace{3pt}},
}

% ---- Quotations -------------------------------------------------------------
\renewenvironment{quote}
  {\begin{tcolorbox}[blanker, breakable, parbox = false,
     left skip = 36pt,
     borderline west = {2.5pt}{0pt}{hairline!45},
     left = 16pt, top = 2pt, bottom = 2pt,
     before skip = 10pt, after skip = 10pt]\color{ink}}
  {\end{tcolorbox}}

% ---- Links ------------------------------------------------------------------
\hypersetup{
  colorlinks = true,
  linkcolor  = accent,
  urlcolor   = accent,
  citecolor  = accent,
  pdftitle   = {\@title},
  pdfsubject = {\tl@program},
  bookmarksnumbered = true,
}

% ---- Cover pieces -----------------------------------------------------------
\newcommand{\tl@coverbanner}{%
  \ifdefempty{\tl@classification}{}{\tl@banner\par}}

\newcommand{\tl@covermark}{\includegraphics[height=144pt]{\tl@programlogo}}

\newcommand{\tl@copyblank}{\rule{16.5pt}{0.6pt}}
\newcommand{\tl@covercontrol}{%
  {\raggedleft\sffamily\color{ink}\setlength{\parskip}{0pt}\linespread{1}%
   \fontsize{8.5pt}{12pt}\selectfont Copy \tl@copyblank\ of \tl@copyblank\par
   \fontsize{9.75pt}{12pt}\selectfont\bfseries\addfontfeature{LetterSpace=5.0}%
   \tl@documentnumber\par}}

\newlength{\tl@labelwidth}
\newcommand*{\tl@gridpos}{t}
\newcommand{\tl@labelfont}{\sffamily\bfseries\color{ink}}

\newcommand{\tl@compliancerow@measure}[2]{%
  \ifdefempty{#2}{}{%
    \settowidth{\dimen@}{\tl@labelfont#1:}%
    \ifdim\dimen@>\tl@labelwidth\setlength{\tl@labelwidth}{\dimen@}\fi}}
\newcommand{\tl@compliancerow@set}[2]{\ifdefempty{#2}{}{#1: & #2 \\}}

\newcommand{\tl@compliancegrid}[1]{%
  \leavevmode\begingroup
  \sffamily\linespread{1}\fontsize{7.9pt}{12pt}\selectfont\color{ink}%
  \renewcommand{\arraystretch}{1}\setlength{\extrarowheight}{0pt}%
  \setlength{\tl@labelwidth}{0pt}%
  \let\tl@compliancerow\tl@compliancerow@measure #1%
  \let\tl@compliancerow\tl@compliancerow@set
  \begin{tabular}[\tl@gridpos]{@{}>{\tl@labelfont}l@{\hspace{12pt}}%
                    >{\raggedright\arraybackslash}%
                    p{\dimexpr\linewidth-\tl@labelwidth-12pt\relax}@{}}%
    #1%
  \end{tabular}%
  \endgroup}

\newcommand{\tl@cab}{%
  \tl@compliancegrid{%
    \tl@compliancerow{Classified By}{\tl@cab@classifiedby}%
    \tl@compliancerow{Derived From}{\tl@cab@derivedfrom}%
    \tl@compliancerow{Declassify On}{\tl@cab@declassifyon}}}

\newcommand{\tl@cdib}{%
  \tl@compliancegrid{%
    \tl@compliancerow{Controlled by}{\tl@cdib@component}%
    \tl@compliancerow{Controlled by}{\tl@cdib@office}%
    \tl@compliancerow{CUI Category}{\tl@cdib@category}%
    \tl@compliancerow{Distribution}{\tl@cdib@distributioncontrol}%
    \tl@compliancerow{POC}{\tl@cdib@poc}}}

\newcommand{\tl@coverlockup}{%
  \ifdefempty{\tl@companylogo}{}{\includegraphics[height=22.5pt]{\tl@companylogo}}}

\newcommand{\tl@coverfoot}{%
  \raggedright\sffamily\setlength{\parskip}{0pt}%
  \linespread{1}\fontsize{7.9pt}{12pt}\selectfont
  \tl@ifcabempty
    {\tl@ifcdibempty
       {\tl@coverlockup}
       {\begin{minipage}[b]{240bp}\tl@coverlockup\end{minipage}\hspace{24bp}%
        \begin{minipage}[b]{240bp}\def\tl@gridpos{b}\tl@cdib\end{minipage}}}
    {\tl@coverlockup\par\vspace{9.5pt}
     \begin{minipage}[t]{240bp}\tl@cab\end{minipage}\hspace{24bp}%
     \begin{minipage}[t]{240bp}\tl@ifcdibempty{}{\tl@cdib}\end{minipage}}}

% ---- Cover page -------------------------------------------------------------
\newcommand{\makecover}{%
  \newgeometry{hmargin=0.75in,top=29.54pt,bottom=31.73pt}%
  \thispagestyle{empty}%
  \begingroup\makeatletter\input{covers/\tl@theme}\par\endgroup
  \clearpage
  \restoregeometry}

\let\maketitle\makecover

\endinput
