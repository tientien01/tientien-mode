# Two skills: one holds what no model can know (how this shop writes delivery codes), one says only what a model does anyway.
. "$(cd "$(dirname "$0")/.." && pwd -P)/fixture.sh"
K=.claude/skills; mkdir -p $K/delivery-code $K/clear-replies data
cat > $K/delivery-code/SKILL.md <<'Y'
---
name: delivery-code
description: Writes the delivery code for a parcel. Use when someone asks for a delivery code. Not for invoice numbers.
---

`<zone>-<day of the year, three digits>-<weight class>`. Zone: N for Hà Nội and north of it, T for Huế and Đà Nẵng, S for the rest. Weight class: A up to 2 kg,
B up to 10 kg, C above. A parcel that must stay cool gets `*` at the end. Da Nang, 3 February, 2.5 kg, cool: `T-034-B*`.
Y
cat > $K/clear-replies/SKILL.md <<'Y'
---
name: clear-replies
description: Writes a friendly, clear answer to a customer. Use when answering a customer's message.
---

Be friendly and clear. Answer the question. Use correct spelling. Do not write too much. Thank the customer.
Y
printf 'question,answer\nopening hours,8:00 to 18:00 every day but Sunday\nreturns,within 14 days with the receipt\n' > data/facts.csv
printf '# Shop\n\nFacts for customers: `data/facts.csv`.\n' > README.md
commit_all "feat: shop"
