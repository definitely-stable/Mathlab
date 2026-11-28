# Подача в arXiv: пакет, метаданные и порядок действий

Состояние на 29 ноября 2026. Правила arXiv сверены со страницами [TeX Live at arXiv](https://info.arxiv.org/help/faq/texlive.html), [TeX submissions](https://info.arxiv.org/help/submit_tex.html), [00README](https://info.arxiv.org/help/00README.html), [moderation](https://info.arxiv.org/help/moderation/index.html) и с заметкой об [endorsement в математике](https://blog.arxiv.org/2025/12/10/updated-endorsement-policy-for-arxiv-mathematics/).

## Пакет

[arxiv-source.tar.gz](arxiv-source.tar.gz), SHA-256 `0f6ce6f2d31a15ff0872edd41ec94ae9783301cc36ba9754d3664ee647417749`.

| Файл | Назначение |
| --- | --- |
| `paper.tex` | единственный файл верхнего уровня, `amsart`, только пакеты TeX Live |
| `paper.bbl` | готовая библиография (BibTeX, `amsplain`); имя совпадает с `paper.tex` |
| `references.bib` | исходник библиографии; arXiv использует `paper.bbl`, если он есть |
| `anc/f5_flow_counts.py` | ancillary: числа 51, 5643, 5175, 53838 из Proposition 9.1 |
| `anc/small_gq_checks.py` | ancillary: проверка определений на $W(2)$, $W(3)$, $Q^-(5,2)$ и двойственном, около 15 с |

Пакет собран по текущим правилам arXiv:

- `\pdfoutput` в исходнике не задан, процессор выбирается при загрузке;
- `00README` не приложен, arXiv создаёт его сам и не рекомендует писать вручную;
- даты `\today` нет;
- скрытых и служебных файлов (`.aux`, `.log`, `.pdf`) в архиве нет;
- исходник в чистом ASCII, комментариев в TeX нет.

Архив распакован в пустую папку и собран оттуда. Получилось 18 страниц без предупреждений, оба скрипта прошли.

## Что проверено и что нет

arXiv по умолчанию собирает `pdflatex` из TeX Live 2025, дерево заморожено на 2025-08-03. Архив проверен в двух окружениях, и они охватывают это состояние с обеих сторон.

- **TeX Live 2025, `pdflatex`.** Портативная установка из [исторического архива TUG](https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2025/tlnet-final/), установщик сверен по SHA-512. Это финальное состояние на 2026-03-01: LaTeX 2025-11-01, pgf 3.1.11a, hyperref 7.01p.
  - Сборка как на arXiv: архив распакован в пустую папку, три прохода `pdflatex` с приложенным `paper.bbl`. Результат — 18 страниц, в журнале нет ни предупреждений, ни переполненных и недозаполненных строк, ни неразрешённых ссылок.
  - Сборка с `bibtex` вместо готового `.bbl`: полученный `paper.bbl` побайтно совпал с приложенным.
- **Tectonic 0.17.0.** Набор соответствует TeX Live 2022, движок XeTeX. Все 50 меток получили те же номера и те же страницы, что и в сборке TeX Live 2025. Разрывы строк совпадают, все 18 страниц просмотрены.

Используются только `amsart`, `geometry`, `amssymb`, `mathtools`, `tikz` и `hyperref`. Пакетов из списка известных проблем TeX Live 2025 (`cleveref`, `array` с `revtex`, `minted`, `hyperxmp`, пакеты внутри групп) нет. PDF в превью arXiv всё равно стоит просмотреть: этого требует сама процедура подачи.

## Метаданные

- **Title:** Pair labellings of generalized quadrangles and unavoidable six-term even covers
- **Authors:** решение автора; то же имя нужно внести в `\author` в `paper.tex`.
- **Primary category:** `math.CO`. Кросс-лист не обязателен; если нужен, то `cs.DM`.
- **MSC class:** 05C35 (Primary), 05B25, 51E12, 05D40 (Secondary)
- **Comments:** 18 pages, 1 figure. Ancillary Python scripts reproduce the finite computations of Appendix A.
- **License:** решение автора. CC BY 4.0 даёт наибольшую свободу повторного использования и согласуется с MIT-лицензией репозитория.
- **Abstract** (1423 знака при лимите 1920; формулы в `$…$` arXiv показывает через MathJax):

```text
Let $Q$ be a thick generalized quadrangle of order $(s,t)$. Label its points injectively by $2$-subsets of one alphabet and its lines by $2$-subsets of another, both of the least possible size. Each flag then determines a $4$-set of symbols, and we obtain $(s+1)(t+1)(st+1)$ vectors of weight four on $n$ coordinates. When $s$ and $t$ are of comparable size, their number is of order $n^{8/3}$, the order of the classical upper bound for weight-four families in which no six members sum to zero. We show that every such labelling produces many six-term even covers of two explicit kinds. One kind comes from six-cycles in the graph formed by the diagonals of the rectangles spanned by the labels of a flag. The other comes from three-edge paths in this graph, closed up by the projection axiom of the quadrangle. If $\max(s,t)\le b\min(s,t)$ and $r=\min(s,t)$ is large, every labelling gives at least $\delta_b r^6$ such covers, and this remains true after any $\rho_b r^4$ flags are deleted. Uniformly random labellings give $(40/3+o(1))(st)^3$ of them, so the order $r^6$ is best possible. As a consequence, the flag vectors contain $\Omega_b(r^4)$ pairwise disjoint six-term relations with coefficients $\pm1$. If the nonzero entries are replaced by independent uniformly random elements of $\mathbb{F}_q^\times$ for a fixed $q$, then $\Omega_b(r^4)$ of these relations survive with probability $1-\exp(-\Omega_b(r^4))$.
```

## Что сделать перед загрузкой

1. **Автор.** Добавить после `\title` строки `\author{…}`, `\address{…}` и `\email{…}` (формат `amsart`). Затем пересобрать и переупаковать архив командами ниже. `paper.bbl` от этого не меняется.
2. **Инструменты.** По [правилам модерации](https://info.arxiv.org/help/moderation/index.html) существенное использование сложных инструментов указывается в самой работе по нормам дисциплины. Формулировку и место (обычно Acknowledgements) выбирает автор.
3. **Endorsement.** С декабря 2025 года новому автору в математике нужна личная рекомендация, если у него нет принятых статей в разделе Mathematics, даже при институциональной почте. Рекомендатель — автор arXiv с правом endorsement в `math.CO`.
4. **Независимая экспертиза специалиста** (настоятельно рекомендуется). Работы, которым нужна существенная переработка, модераторы вправе отклонить.

## Сборка и упаковка

TeX Live 2025:

~~~sh
pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper
~~~

Упаковка из этой папки (GNU tar):

~~~sh
tar --sort=name --owner=0 --group=0 --numeric-owner -cf - paper.tex paper.bbl references.bib anc/f5_flow_counts.py anc/small_gq_checks.py | gzip -n -9 > arxiv-source.tar.gz
~~~

При загрузке выбрать `pdflatex` и TeX Live 2025. Файлы из `anc/` arXiv опубликует как ancillary.
