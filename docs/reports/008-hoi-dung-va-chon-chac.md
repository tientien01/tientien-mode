# 008: Bốn skill để hỏi cho đúng và chọn cho chắc

2027-01-01 · đọc khoảng 5 phút · **chưa được bạn chấp nhận** (chỉ bạn đổi được dòng này)

## Tóm tắt

"Skill" là bản hướng dẫn mà trợ lý AI (gọi là agent) mở ra khi cần. Đợt 2 thêm bốn skill:

- **`rephrase`**: bạn nói mơ hồ, nó viết lại thành yêu cầu rõ ràng và chưa làm gì khi bạn chưa đồng ý.
- **`research-decision`**: giúp chọn công nghệ dựa trên tài liệu chính thức và các dự án tương tự, có link và ngày đọc.
- **`help`**: dự án đang ở đâu, cái gì hỏng, nên gõ gì tiếp theo.
- **`choose-model`**: đề xuất model và mức suy nghĩ cho từng vai trò. Chỉ bạn gọi được skill này.

Tất cả nằm trên nhánh `feat/clear-replies`. Bản 0.9.0 đang cài trên máy bạn chưa có.

Lệnh ở các mục "Tự kiểm tra" chạy trong **Git Bash**, tại thư mục gốc của dự án. Chúng không gửi gì ra mạng và không sửa file nào của dự án.

## 1. Hỏi, chọn và tìm đường

### Trước đây hỏng ở đâu

Trong một đề thử, chủ tiệm bánh nói rằng app hay bị khựng, muốn nó mượt hơn "kiểu cho xếp hàng ấy", và đừng trừ tiền khách hai lần
nữa. Không có skill, agent viết lại khá tốt, nhưng cả ba lần đều không ghi rõ đâu là điều nó tự đoán. Khi chọn công nghệ, nó không
đưa link nào.

### Bây giờ

`rephrase` tách thành hai mục tiêu, nói "xếp hàng" có thể hiểu theo hai nghĩa và nó chọn nghĩa nào, liệt kê điều nó
đoán, rồi chỉ hỏi một câu. `research-decision` mở tài liệu thật và nói rõ hoàn cảnh của bạn khác số đông ở đâu.
`help` chỉ đọc và đưa sẵn câu để gõ.

### Đoạn làm việc đó

Luật nguồn của `research-decision` (tiếng Anh, vì agent đọc): kết quả tìm kiếm chưa phải là nguồn, phải mở trang ra đọc.

[SKILL.md, dòng 29](../../skills/research-decision/SKILL.md#L29)

```text
Open them; a search result is not a source. Read today, each with its full link:

- the official documentation of each option you may recommend, for the fact it is needed for;
- two to four real projects like this one in size or kind, and what they use: their own repository or
  documentation, not an article about them.
```

<!-- no check: a rule for an agent; no command proves that it is always followed -->

### Đã thử thật chưa

Rồi: cùng một yêu cầu, 3 lần không có skill và 3 lần có. Có hai cách chấm: 10 tiêu chí đúng/sai, và đặt hai câu trả lời cạnh
nhau rồi hỏi bản nào giúp người đọc hơn, người chấm không biết bản nào có skill ("so mù"). Người chấm là các AI: Claude và Codex. Codex hết
hạn mức giữa chừng, nên tổng số phiếu mỗi dòng khác nhau.

| Skill | Không có, đúng trên 10 | Có skill | So mù: phiếu cho bản có skill |
|---|---|---|---|
| `rephrase` | 7, 8, 7 | 10, 10, 10 | 0 trên 15 |
| `research-decision` | 6, 6, 6 | 10, 10, 10 | 0 trên 12 |
| `help`, lần đầu | 7, 6, 8 | 9, 9, 9 | 6 trên 12 |
| `help`, sau khi sửa skill | | 10, 9, 10 | 5 trên 5 |
| `choose-model` | 7, 7, 7 | 10, 10, 10 | 10 trên 12 |

**Hai dòng đầu là tin xấu.** Bản có skill đủ ý hơn nhưng dài hơn nhiều (`rephrase` khoảng 656 từ so với 417), nên người chấm luôn chọn
bản ngắn. Với `rephrase`, họ còn chê vài điều suy đoán chưa có căn cứ. Tôi đã rút gọn cách trình bày của cả hai, nhưng **chưa thử lại**, vì đợt này đã dùng 13,9 trên trần 14 USD.

Agent cũng tự gọi đúng skill trong 10 trên 10 câu, gồm 4 câu không nên gọi skill nào.

## 2. Mức suy nghĩ của Claude không còn bị bỏ rơi

### Trước đây hỏng ở đâu

Trong file cài đặt `.tientien/profile.yaml`, bạn có thể ghi vai trò soát lỗi dùng `claude-opus@high`, nghĩa là model Opus, suy nghĩ kỹ. Script tạo file cho
agent đọc được chữ `high` rồi bỏ đi mà không báo. Agent chạy ở mức mặc định, còn bạn tưởng nó đang suy nghĩ kỹ.

### Bây giờ

Mức suy nghĩ được ghi vào file của agent, và mức cao nhất `max` cũng được nhận. Dòng `models_checked` trong cài đặt ghi ngày chọn model;
quá 90 ngày bạn nhận một lời nhắc. Con số 90 là tôi đoán.

### Đoạn code làm việc đó

Dòng này thêm `effort` (mức suy nghĩ) vào file, trừ khi bạn không đặt mức nào (hoặc đặt `none`, `minimal`, hai mức Claude không có):

[gen_roles.sh, dòng 166](../../skills/tientien-mode/scripts/gen_roles.sh#L166)

```sh
      (rt == "" || r[2] ~ /^(-|none|minimal)$/ ? "" : "effort: " r[2] "\n"), header, text >dst # read-only: git diff (R19)
```

### Tự kiểm tra

Lệnh tạo một dự án giả trong thư mục tạm, chạy khoảng 2 giây:

```sh
d=$(mktemp -d); mkdir "$d/.tientien"
printf 'roles:\n  reviewer: claude-opus@high\n' > "$d/.tientien/profile.yaml"
sh skills/tientien-mode/scripts/gen_roles.sh --root "$d" > /dev/null
grep -E "^(model|effort)" "$d/.claude/agents/tt-reviewer.md"
```

Nó in `model: opus` rồi `effort: high`. Đổi `high` thành mức khác để thử.

### Đã thử thật chưa

Có test, trượt trước khi sửa và đạt sau khi sửa. Tôi chưa chạy một agent thật để đo nó có suy nghĩ kỹ hơn không.

## Những quyết định bạn nên biết

- **Hồ sơ quyết định chỉ viết khi đủ ba điều:** khó đảo ngược, sau này có người hỏi vì sao, và có lựa chọn khác bị loại. Còn
  lại chỉ ghi một dòng trong kế hoạch. Tài liệu gốc `work-types.md` còn nói khác, chờ bạn quyết: sửa file đó theo quy tắc mới, hay lần nào cũng viết hồ sơ (câu Q4 trong kế hoạch).
- **`choose-model` không tự bật Codex:** gửi mã cho hãng khác là quyền của bạn.
- **Hoàn tác:** xem cuối báo cáo 010, vì ba đợt nằm chung các commit (lần lưu trong git).

## Những gì chưa chắc

- Bản rút gọn của `rephrase` và `research-decision` chưa được thử lại. Bạn dùng thử là phép đo tốt nhất.
- Mỗi bên chỉ 3 lần, một đề, một model: đây là xu hướng, không phải bằng chứng chắc chắn.
- Lần thử sau khi sửa của `help` chỉ có một người chấm là Codex, để không vượt trần chi phí.
- Chưa chạy skill nào trên Codex, macOS hay Linux.

## Muốn xem kỹ hơn

[Kế hoạch](../plans/completed/own-skills-2.md) · [từng lượt thử](../../evals/results/2027-01-01-own-skills/runs.jsonl) ·
[lý do của từng phiếu so mù](../../evals/results/2027-01-01-own-skills/pairs.jsonl)
