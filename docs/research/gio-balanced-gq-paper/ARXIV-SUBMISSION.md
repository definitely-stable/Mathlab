# Подача в arXiv: пакет, метаданные и пошаговый гайд

Состояние на 29 ноября 2026. Правила сверены со страницами arXiv:

- [TeX Live at arXiv](https://info.arxiv.org/help/faq/texlive.html)
- [TeX submissions](https://info.arxiv.org/help/submit_tex.html)
- [00README](https://info.arxiv.org/help/00README.html)
- [Metadata](https://info.arxiv.org/help/prep.html)
- [Licenses](https://info.arxiv.org/help/license/index.html)
- [Ancillary files](https://info.arxiv.org/help/ancillary_files.html)
- [Endorsement](https://info.arxiv.org/help/endorsement.html) и [политика endorsement для математики](https://blog.arxiv.org/2025/12/10/updated-endorsement-policy-for-arxiv-mathematics/)
- [Расписание](https://info.arxiv.org/help/availability.html)
- [Новые версии](https://info.arxiv.org/help/replace.html)
- [Moderation](https://info.arxiv.org/help/moderation/index.html)

## Пакет

[arxiv-source.tar.gz](arxiv-source.tar.gz), SHA-256 `15fff0649348f76e5d834e8238078d8c854ff4b22457b10028339790c70b294a`.

| Файл | Назначение |
| --- | --- |
| `paper.tex` | единственный файл верхнего уровня, `amsart`, только пакеты TeX Live |
| `paper.bbl` | готовая библиография (BibTeX, `amsplain`); имя совпадает с `paper.tex` |
| `references.bib` | исходник библиографии; arXiv использует `paper.bbl`, если он есть |
| `anc/f5_flow_counts.py` | ancillary: числа 51, 5643, 5175, 53838 из Proposition 9.1 |
| `anc/small_gq_checks.py` | ancillary: проверка определений на $W(2)$, $W(3)$, $Q^-(5,2)$ и двойственном, около 15 с |

В статье указаны автор Dmitry Zakharov и email `ynagi-wm@mail.ru` (он печатается в конце статьи, как принято в `amsart`). Перед списком литературы стоит абзац «Use of AI tools» об использовании моделей GPT и Claude.

Пакет собран по текущим правилам arXiv:

- `\pdfoutput` в исходнике не задан, процессор выбирается при загрузке;
- `00README` не приложен, arXiv создаёт его сам и не рекомендует писать вручную;
- даты `\today` нет;
- скрытых и служебных файлов в архиве нет;
- исходник в чистом ASCII, комментариев в TeX нет.

## Что проверено

arXiv по умолчанию собирает `pdflatex` из TeX Live 2025, дерево заморожено на 2025-08-03. Архив проверен в двух окружениях, и они охватывают это состояние с обеих сторон.

- **TeX Live 2025, `pdflatex`.** Портативная установка из [исторического архива TUG](https://ftp.math.utah.edu/pub/tex/historic/systems/texlive/2025/tlnet-final/), финальное состояние на 2026-03-01: LaTeX 2025-11-01, pgf 3.1.11a, hyperref 7.01p.
  - Сборка как на arXiv: архив распакован в пустую папку, три прохода `pdflatex` с приложенным `paper.bbl`. Результат — 18 страниц, в журнале нет ни предупреждений, ни переполненных и недозаполненных строк, ни неразрешённых ссылок.
  - Сборка с `bibtex`: полученный `paper.bbl` побайтно совпал с приложенным.
  - Оба скрипта из `anc/` запущены из распакованного архива и прошли.
- **Tectonic 0.17.0** (набор TeX Live 2022, движок XeTeX): до добавления автора все 50 меток стояли на тех же страницах, разрывы строк совпадали.

Используются только `amsart`, `geometry`, `amssymb`, `mathtools`, `tikz` и `hyperref`. Пакетов из списка известных проблем TeX Live 2025 нет.

## Метаданные (вставлять в форму arXiv как есть)

- **Title:** `Pair labellings of generalized quadrangles and unavoidable six-term even covers`
- **Authors:** `Dmitry Zakharov`. arXiv требует порядок «Имя Фамилия», без запятой. Аффилиацию, если появится, пишут в скобках: `Dmitry Zakharov (Independent researcher)` или название организации. Сейчас в статье её нет, и это допустимо.
- **Primary category:** `math.CO`. Кросс-лист не обязателен; если нужен, то `cs.DM`.
- **Comments:** `18 pages, 1 figure. Ancillary Python scripts reproduce the finite computations of Appendix A.`
- **MSC class:** `05C35 (Primary) 05B25, 51E12, 05D40 (Secondary)`
- **ACM class, Report number, Journal-ref, DOI:** оставить пустыми. Journal-ref и DOI добавляют только после публикации в журнале.
- **Abstract** (1423 знака при лимите 1920; формулы в `$…$` arXiv показывает через MathJax):

```text
Let $Q$ be a thick generalized quadrangle of order $(s,t)$. Label its points injectively by $2$-subsets of one alphabet and its lines by $2$-subsets of another, both of the least possible size. Each flag then determines a $4$-set of symbols, and we obtain $(s+1)(t+1)(st+1)$ vectors of weight four on $n$ coordinates. When $s$ and $t$ are of comparable size, their number is of order $n^{8/3}$, the order of the classical upper bound for weight-four families in which no six members sum to zero. We show that every such labelling produces many six-term even covers of two explicit kinds. One kind comes from six-cycles in the graph formed by the diagonals of the rectangles spanned by the labels of a flag. The other comes from three-edge paths in this graph, closed up by the projection axiom of the quadrangle. If $\max(s,t)\le b\min(s,t)$ and $r=\min(s,t)$ is large, every labelling gives at least $\delta_b r^6$ such covers, and this remains true after any $\rho_b r^4$ flags are deleted. Uniformly random labellings give $(40/3+o(1))(st)^3$ of them, so the order $r^6$ is best possible. As a consequence, the flag vectors contain $\Omega_b(r^4)$ pairwise disjoint six-term relations with coefficients $\pm1$. If the nonzero entries are replaced by independent uniformly random elements of $\mathbb{F}_q^\times$ for a fixed $q$, then $\Omega_b(r^4)$ of these relations survive with probability $1-\exp(-\Omega_b(r^4))$.
```

## Пошаговый гайд

### Шаг 1. Учётные записи (один раз)

1. **ORCID.** Зарегистрироваться на [orcid.org](https://orcid.org) под именем Dmitry Zakharov и с тем же email. ORCID нужен для различения авторов: в комбинаторике на arXiv уже публикуется автор с похожим именем (Dmitrii Zakharov). Без ORCID статьи могут склеиться в базах вроде zbMATH, MathSciNet и Google Scholar.
2. **arXiv.** Зарегистрироваться на [arxiv.org/user/register](https://arxiv.org/user/register).
   - Имя латиницей, ровно как в статье: Dmitry Zakharov.
   - Email `ynagi-wm@mail.ru`, на него придут код endorsement и письма модерации.
   - В профиле привязать ORCID.

### Шаг 2. Endorsement для math.CO

С декабря 2025 года новому автору без прежних статей в разделе Mathematics нужна личная рекомендация, даже при институциональной почте. Без неё отправить статью нельзя.

1. Войти в arXiv, нажать **Start New Submission** и выбрать категорию `math.CO`. Система сообщит, что нужен endorsement, и пришлёт письмо с запросом: в нём есть ссылка и шестизначный код.
2. Найти рекомендателя. Это активный автор arXiv с правом endorsement в математике, лучше всего специалист по экстремальной комбинаторике или конечной геометрии, который знает вас или готов прочитать статью. Его право можно проверить по ссылке «Which of these authors are endorsers?» на странице любой его статьи.
3. Написать ему лично, одному человеку за раз. arXiv прямо называет неуместной рассылку запросов многим людям сразу или повторные напоминания. Приложить PDF и письмо arXiv с кодом. Образец письма:

```text
Subject: arXiv endorsement request (math.CO)

Dear Professor ...,

I am preparing to post to arXiv (math.CO) the paper "Pair labellings of
generalized quadrangles and unavoidable six-term even covers" (PDF
attached). It shows that every pair labelling of a balanced generalized
quadrangle produces Theta(r^6) six-term even covers, even after deleting
a positive fraction of the flags, and that this order is sharp.

As a first-time submitter to arXiv Mathematics I need an endorsement.
If you are willing to endorse me, the arXiv request is below; the code
is entered at https://arxiv.org/auth/endorse. I would also be grateful
for any comments on the paper.

Best regards,
Dmitry Zakharov
ynagi-wm@mail.ru
```

4. Рекомендатель вводит код на [arxiv.org/auth/endorse](https://arxiv.org/auth/endorse), после чего отправка становится доступна.

### Шаг 3. Последняя проверка перед загрузкой

1. Прочитать [paper.pdf](paper.pdf) целиком. Проверить имя, email и абзац «Use of AI tools» в конце: формулировка должна точно описывать, как использовались модели. Если нужно, назвать конкретные версии моделей и уточнить их роли. После правки — пересобрать и переупаковать (команды ниже).
2. Выбрать лицензию. Выбор необратим для этой версии; другая версия может получить другую лицензию.
   - **CC BY 4.0** — открытая и совместимая с MIT-лицензией репозитория. Многие журналы её допускают, но политику выбранного журнала нужно проверить ([Sherpa Romeo](https://openpolicyfinder.jisc.ac.uk/)).
   - **arXiv non-exclusive license 1.0** — самый безопасный вариант, если журнал ещё не выбран.
   - CC0 не подходит: он мешает передаче авторских прав журналу.
3. Желательно: дать статью прочитать специалисту. Работы, которым нужна существенная переработка, модераторы вправе отклонить. Кроме того, все версии на arXiv остаются публичными навсегда.
4. Выбрать время. Приём закрывается в 14:00 по восточному времени США, объявления выходят в 20:00 по тому же времени, с воскресенья по четверг. Зимой это 22:00 и 04:00 следующего дня по Москве; по вашему времени (UTC+5) — полночь и 06:00. Отправленное с четверга 14:00 до понедельника 14:00 выходит в воскресенье или понедельник вечером по ET. 25 декабря 2026 года объявлений нет.

### Шаг 4. Загрузка

1. **Start New Submission.** Подтвердить контактные данные, указать, что вы автор, выбрать лицензию и принять условия.
2. **Category:** `math.CO`; кросс-лист, если нужен, можно запросить и позже.
3. **Add Files:** загрузить `arxiv-source.tar.gz` целиком. arXiv распакует его. Проверить список: `paper.tex`, `paper.bbl`, `references.bib`, `anc/f5_flow_counts.py`, `anc/small_gq_checks.py`. Файлы из `anc/` станут ancillary и получат отдельные ссылки на странице статьи.
4. **Process:** компилятор `pdflatex`, TeX Live 2025, оба значения по умолчанию. Открыть журнал и PDF и сверить с [paper.pdf](paper.pdf):
   - 18 страниц;
   - имя на первой странице;
   - рисунок на странице 4;
   - список литературы и email на странице 18;
   - штамп arXiv слева на первой странице (это нормально).
5. **Metadata:** вставить поля из раздела выше. Автор — `Dmitry Zakharov`, не «Zakharov Dmitry».
6. **Preview:** проверить, как выглядят аннотация и формулы. Затем **Submit**. Придёт письмо с номером вида `submit/1234567`.
7. До объявления отправку можно отозвать на свою доработку кнопкой **Unsubmit** на странице пользователя, исправить и отправить снова.
8. Модерация может поставить статью on hold или перенести в другую категорию. Отвечать на письма модераторов коротко и по существу.

### Шаг 5. После объявления

1. Статья получит номер вида `2612.xxxxx` и страницу `arxiv.org/abs/2612.xxxxx` со ссылками на PDF, исходник и ancillary-файлы. Проверить, что всё открывается.
2. Привязать статью в ORCID, а позже в Google Scholar и zbMATH.
3. Записать номер arXiv в [README](README.md) этой папки и поставить git-тег на коммит с отправленным архивом, например `arxiv-v1`.
4. Разослать ссылку нескольким специалистам по теме и попросить замечания.
5. Не переписывать историю ветки `main`: статья ссылается на коммит `f42aa108` публичного репозитория.

### Шаг 6. Исправления и новые версии

- Ошибки исправляются новой версией: **Replace** на странице пользователя. Все прежние версии остаются публичными. В поле Comments кратко указать, что изменилось.
- Номер журнала и DOI добавляются после публикации без новой версии, правкой метаданных.
- Полностью удалить статью нельзя, можно только объявить отзыв новой версией.

### Шаг 7. Журнал

1. Подавать в журнал можно сразу после объявления на arXiv; почти все математические журналы принимают статьи с препринтом. Многие принимают ссылку на arXiv вместо загрузки файлов.
2. Ориентиры:
   - реалистичные — The Electronic Journal of Combinatorics (открытый доступ без платы), Discrete Mathematics, European Journal of Combinatorics;
   - амбициознее — Combinatorics, Probability and Computing;
   - при акценте на кодах — Designs, Codes and Cryptography.

   Окончательный выбор лучше сделать после отзыва специалиста.
3. Проверить правила журнала об использовании ИИ: обычно требуют заявление, и абзац в конце статьи его закрывает.
4. В сопроводительном письме дать номер arXiv, кратко сформулировать результат и упомянуть ancillary-скрипты.

## Сборка и упаковка

Если в статье что-то меняется, нужно пересобрать на TeX Live 2025:

~~~sh
pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper
~~~

Затем упаковать из этой папки (GNU tar):

~~~sh
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime='2026-11-28 12:00:00Z' -cf - paper.tex paper.bbl references.bib anc | gzip -n -9 > arxiv-source.tar.gz
~~~

С этими параметрами архив воспроизводится побайтно, пока файлы не меняются. После упаковки стоит распаковать архив в пустую папку и собрать там ещё раз, чтобы убедиться, что ничего не потерялось.
