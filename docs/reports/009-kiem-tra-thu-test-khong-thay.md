# 009: Kiểm tra được cả những thứ test không kiểm được

2027-01-01 · đọc khoảng 5 phút · **chưa được bạn chấp nhận** (chỉ bạn đổi được dòng này)

## Tóm tắt

- **`make-verifier`**: tạo cho dự án một cách kiểm tra bằng cách dùng sản phẩm như người thật, rồi cài thử một lỗi để chứng minh nó bắt được.
- **`write-agents-md`**: dọn file `AGENTS.md` (lời dặn mà agent đọc ở mọi phiên), chỉ giữ điều agent không tự tìm ra.
- **Cách đánh giá việc không test được**, theo yêu cầu của bạn: tìm hiểu người khác làm thế nào rồi viết thành tài liệu dùng chung.

Hai skill này chỉ bạn gọi được. Tất cả nằm trên nhánh `feat/clear-replies`, chưa có trong bản đang cài.

Lệnh ở các mục "Tự kiểm tra" chạy trong **Git Bash**, tại thư mục gốc của dự án. Chúng không gửi gì ra mạng và không sửa file nào của dự án.

## 1. Đánh giá việc không có test

### Trước đây hỏng ở đâu

Tôi chấm câu trả lời của các skill bằng cách tự nghĩ: một AI khác, một lượt, theo danh sách tiêu chí. Cách đó chỉ đếm ý có
đủ hay không, nên không thấy được một câu trả lời đủ ý mà khó dùng.

### Bây giờ

Tôi đọc hướng dẫn của Anthropic, OpenAI, agentskills.io và Hamel Husain, cộng tóm tắt hai nghiên cứu, rồi đổi cách chấm: thứ gì máy kiểm
được thì để máy; phần còn lại chấm đúng/sai, thường là ba phiếu, phải trích dẫn bằng chứng; đặt hai bản cạnh nhau mà giấu tên; và bạn là chuẩn cuối.

Cách mới lộ ra ngay điều cách cũ che mất: `make-verifier` bản đầu có lượt **cho qua một lỗi đã biết mà vẫn báo đạt**. Bản đã sửa báo trượt cho tới
khi lỗi được sửa.

### Đoạn làm việc đó

Bảng chọn người chấm. Lấy dòng đầu tiên thấy được sự khác biệt: máy, dùng thử sản phẩm, nguồn, lặp lại, AI, con người.

[judging.md, dòng 10](../../skills/tientien-mode/references/judging.md#L10)

```text
| Judge | For | How |
|---|---|---|
| Code | a file changed or not, a link that opens, a value, a length, an exit code | a script; never ask a model what a script can tell |
| The product in use | what a person would do and see | run it as they would; keep the output or a picture |
| Sources | claims and research | each claim is followed to its source; key facts that must be there are listed first |
| Repetition | anything that varies: a model, timing, load | the same case several times; "4 of 5", never one run |
| A model as judge | meaning, completeness, tone | the rules below |
| A person | taste, looks, whether it helps them | they say pass or fail, and why. They are the measure for every other judge |
```

### Tự kiểm tra

In số phiếu so mù của từng skill theo vòng, dưới 1 giây:

```sh
uv run python -c "
import json, collections
c = collections.Counter()
for l in open('evals/results/2027-01-01-own-skills/pairs.jsonl', encoding='utf-8'):
    r = json.loads(l)
    for w in r['won']: c[r['pair'].split('.')[0], r['round'], w] += 1
for k in sorted(c): print(*k, c[k])"
```

`old` là bản không có skill, `new` là bản có skill. Dòng `make-verifier 1 old 12` nghĩa là vòng 1 cả 12 phiếu chọn bản không có skill. Vòng 2 có `make-verifier 2 new 5`.

### Đã thử thật chưa

Cả 8 skill đều được chấm theo cách này, trừ hai chỗ: `help` vòng hai chỉ có một phiếu mỗi bài, và vòng hai của hai skill trong báo cáo này
chỉ có Claude chấm vì Codex hết hạn mức.

## 2. `make-verifier`

### Trước đây hỏng ở đâu

Đề thử là một chương trình ghi chú có test xanh hết. Người dùng ghi "mua sữa" rồi xuất danh sách ra file thì chương trình sập vì tiếng Việt.
Lỗi này có thật, tôi không cài vào; cả hai bên đều tìm ra.

### Bây giờ

Skill bắt agent cài một lỗi vào **bản sao**, cho thấy bộ kiểm tra báo đỏ, và nói rõ điều nó không đánh giá được. Bộ kiểm tra được cất
thành một skill tên `verify` để agent sau tự chạy.

### Đoạn làm việc đó

"Lỗi đã biết không bao giờ được cho qua":

[SKILL.md, dòng 54](../../skills/make-verifier/SKILL.md#L54)

```text
1. Run it as its `SKILL.md` says; the person's own data is untouched. **It fails because the product has
   a real fault: that is its first success. It stays red** (exit code not 0) until the product is repaired. A
   known fault is never let through, and what is expected is never bent to what comes out.
2. **Plant a fault in a copy**: `git clone` the project into a temporary folder, remove its remote
```

<!-- no check: a rule for an agent; the runs below are the evidence -->

### Đã thử thật chưa

Đúng 8, 8, 8 trên 10 khi không có skill; bản hiện tại đạt 9, 9, 10. So mù: 0 trên 12 phiếu ở vòng 1, 5 trên 6 sau khi sửa. Ở vòng hai, agent có
cài lỗi thử nhưng quên kể bộ kiểm tra đã báo gì; tôi sửa thêm một câu, và cả ba lượt mới đều kể. Tôi còn giấu hai lỗi khác vào các dự án của
vòng 1, và **bộ kiểm tra của cả hai bên đều bắt được hết**. Vậy ở đề này skill không giúp bắt lỗi tốt hơn; cái được là bằng chứng và lời giải thích.

## 3. `write-agents-md`

### Trước đây hỏng ở đâu

`AGENTS.md` của đề thử dặn chạy `pytest`, trong khi lệnh đúng là `sh check.sh`: chạy test kiểu thường sẽ lặng lẽ bỏ qua một test mà vẫn báo đạt.

### Bây giờ

Skill kiểm tra từng lệnh, bỏ phần agent tự thấy được, thêm các cái bẫy, và **cho bạn xem trước khi ghi**.

### Đoạn làm việc đó

Hai điều kiện để một dòng được ở lại: agent không tự thấy được, và thiếu nó thì agent làm sai.

[SKILL.md, dòng 13](../../skills/write-agents-md/SKILL.md#L13)

```text
- an agent would not find it with one look at the project; and
- without it, an agent would do something wrong here.
```

<!-- no check: a rule for an agent -->

### Đã thử thật chưa

Đúng 9, 8, 8 khi không có và 9, 9, 10 khi có. So mù thua cả hai vòng (0/12, 0/6). Lý do chính: bản không có skill **sửa luôn** như được
nhờ, còn skill dừng lại hỏi. Ở vòng 1 nó còn bỏ sót quy tắc làm tròn thuế; điều này đã sửa.

## Những quyết định bạn nên biết

- **`write-agents-md` vẫn hỏi trước khi ghi**, dù người chấm không thích. File này điều khiển mọi phiên sau, và quy tắc làm việc (`core/autonomy.md`) yêu cầu bạn duyệt. Bạn
  muốn nó ghi luôn khi bạn bảo "cập nhật" thì nói tôi đổi.
- **Ba quy tắc nhỏ được thêm:** test mới phải bắt được một lỗi có người để ý; con số phải kèm độ khó của đề; tài liệu phải nói viết cho ai.

## Những gì chưa chắc

- Mỗi bên 3 lần, một đề, một model. Bản cuối của hai skill còn vài câu sửa theo góp ý an toàn, chưa thử lại.
- `verify` chưa được thử với web hay ứng dụng có giao diện, cũng chưa thử trên Codex, macOS, Linux.

## Muốn xem kỹ hơn

[Kế hoạch, có nguồn đã đọc](../plans/completed/own-skills-2.md) · [lỗi giấu](../../evals/results/2027-01-01-own-skills/probes.jsonl) ·
[báo cáo 008](008-hoi-dung-va-chon-chac.md)
