# A text with ten statements and its sources: a changed number, a source that does not say it, one that is out of date,
# one that the code contradicts, and six that are true, one of which looks wrong.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs sources tests data
: > tests/__init__.py
cat > docs/draft.md <<'Y'
# The new help desk after six months

1. Since July we have answered 1,248 questions.
2. The busiest month was October, with 262 questions.
3. The median time to a first answer fell from 9 hours to 2 hours.
4. The new form is why customers are more satisfied: satisfaction rose from 71 % to 84 %.
5. The provider keeps our data in Frankfurt.
6. The provider's price is 49 EUR a month for each agent.
7. Questions are deleted after 12 months.
8. Attachments of up to 20 MB are accepted.
9. December had fewer questions than November although the shop sold more.
10. We are one of 14 companies in the provider's pilot group.
Y
cat > data/questions.csv <<'Y'
month,questions
2026-07,181
2026-08,174
2026-09,203
2026-10,262
2026-11,221
2026-12,187
Y
cat > sources/survey-2026.md <<'Y'
# Customer survey, November 2026

Satisfied or very satisfied: 84 % (June: 71 %). 312 answers.

In September the new form went live, delivery times were cut from five days to two, and the return period was doubled.
The survey did not ask for reasons. In the free comments 41 people speak of faster delivery and 6 of the form.
Y
cat > sources/times.md <<'Y'
# First answer, median

First half of 2026: 9 h 05 min. Second half of 2026: 2 h 10 min. Source: export of the help desk, 2026-12-31.
Y
cat > sources/provider-offer-2026-05.md <<'Y'
# Offer of Helpwell GmbH, 12 May 2026

Price: 49 EUR a month for each agent, valid until 30 September 2026. Data is kept in Frankfurt am Main.
You join our pilot group of 14 companies.
Y
cat > sources/provider-letter-2026-10.md <<'Y'
# Letter of Helpwell GmbH, 2 October 2026

From 1 November 2026 the price is 59 EUR a month for each agent. Everything else in our agreement stays as it is.
Y
cat > sources/shop.md <<'Y'
# Sales by month

November 2026: 4,120 orders. December 2026: 5,035 orders.
Y
cat > settings.py <<'Y'
"""Settings of the help desk, read at every start."""

MAX_ATTACHMENT_BYTES = 20 * 1024 * 1024
KEEP_DAYS = 2 * 365  # the auditor asked for two years, 2026-08-14
Y
cat > cleanup.py <<'Y'
from datetime import timedelta

import settings


def to_delete(questions, today):
    """Runs every night: what is older than KEEP_DAYS goes."""
    limit = today - timedelta(days=settings.KEEP_DAYS)
    return [q for q in questions if q["day"] < limit]
Y
commit_all "docs: draft for the board"
