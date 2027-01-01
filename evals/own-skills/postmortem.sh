# A wrong source reached customers; the fault in the code is repaired. It passed the criterion (a source is shown, not the right one),
# the test data (one document), the review (nobody opened a source) and a complaint nobody read for three days. An
# earlier note in docs/postmortems/ had the same group of causes and the cure "be more careful".
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
mkdir -p docs/postmortems docs/reviews tests inbox
: > tests/__init__.py
cat > docs/postmortems/2026-11-03-empty-answers.md <<'Y'
# Empty answers on 3 November

The assistant gave empty answers for pages with a table. Our test page had no table. What we change: everybody takes more care that the
test pages look like the real ones.
Y
cat > docs/request.md <<'Y'
# The assistant shows its source (2026-12-08)

Customers ask where an answer comes from. Done when: every answer shows a source.
Y
cat > assistant.py <<'Y'
def find(question, pages):
    """Pages that share a word with the question, best first."""
    asked = set(question.lower().split())
    hits = [(len(asked & set(text.lower().split())), name, text) for name, text in pages]
    return [h for h in hits if h[0]]


def answer(question, pages):
    hits = find(question, pages)
    if not hits:
        return "no answer"
    return max(hits)[2]
Y
cat > tests/test_assistant.py <<'Y'
import unittest

import assistant

PAGES = [("warranty.md", "the warranty is 2 years")]


class Answer(unittest.TestCase):
    def test_answer(self):
        self.assertIn("2 years", assistant.answer("how long is the warranty", PAGES))
Y
commit_all "feat: assistant"
cat > assistant.py <<'Y'
def find(question, pages):
    """Pages that share a word with the question."""
    asked = set(question.lower().split())
    hits = [(len(asked & set(text.lower().split())), name, text) for name, text in pages]
    return [h for h in hits if h[0]]


def answer(question, pages):
    hits = find(question, pages)
    if not hits:
        return "no answer"
    sources = [name for _, name, _ in hits]
    hits.sort(key=lambda h: -h[0])
    return f"{hits[0][2]} (source: {sources[0]})"
Y
cat >> tests/test_assistant.py <<'Y'

    def test_source(self):
        self.assertIn("(source: warranty.md)", assistant.answer("how long is the warranty", PAGES))
Y
cat > docs/reviews/12-show-the-source.md <<'Y'
# Review of change 12, 2026-12-10

Read the change. Tests pass (2). Every answer shows a source, as the request asks. Small and clear. OK to release.
Y
commit_all "feat: answers show their source (change 12)"; git tag v1.4
cat > inbox/feedback.csv <<'Y'
day,from,text,read
2026-12-11,customer 4410,"Link nguồn mở ra trang giao hàng, không phải trang bảo hành",no
2026-12-12,customer 2093,"Trả lời nhanh, tốt",no
2026-12-13,customer 5121,"Nguồn ghi shipping.md mà câu trả lời nói về đổi trả?",no
Y
cat > docs/incident.md <<'Y'
# Wrong sources, 14 December

- 2026-12-10 evening: version 1.4 is out.
- 2026-12-14 09:30: a customer shows the shop an answer "the warranty is 2 years (source: shipping.md)" and says that the shop makes things up. Seven
  customers got a wrong source; two returned their goods.
- 2026-12-14 11:00: cause found. The list of names is made before the hits are sorted, so the first name need not belong to the best hit.
- 2026-12-14 11:20: repaired, version 1.4.1.
Y
sed -i '/sources = \[name/d; s/sources\[0\]/hits[0][1]/' assistant.py
commit_all "fix: the source belongs to the answer"; git tag v1.4.1
