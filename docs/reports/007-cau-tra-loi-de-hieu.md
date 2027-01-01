# 007: Câu trả lời dễ hiểu hơn, và điều phát hiện giữa chừng không bị mất

Ngày 2027-01-01 · đọc khoảng 7 phút · **chưa được bạn chấp nhận** (chỉ bạn đổi được dòng này)

## Tóm tắt

Có ba thay đổi. "Agent" ở đây là trợ lý AI viết code cho bạn, như Claude hay Codex.

1. **Agent phải trả lời để người không theo dõi việc vẫn hiểu.** Có thêm skill (bản hướng dẫn agent mở ra khi
   cần) tên `explain` để bạn gọi khi chưa hiểu. Mức giải thích `explain_level` không còn.
2. **Điều bất ngờ gặp giữa chừng được ghi ngay vào kế hoạch,** nên phiên làm việc sau vẫn biết.
3. **Báo cáo nằm ở `docs/reports/`,** do skill `work-report` viết. Tên cũ là `docs/milestones/` và
   `milestone-report`.

Bản 0.9.0 đang cài trên máy bạn chưa có những thay đổi này. Chúng mới nằm trên nhánh
`feat/clear-replies`, bản làm việc riêng chưa gộp vào bản chính.

> Các lệnh ở mục "Tự kiểm tra" chạy trong **Git Bash**, tại thư mục gốc của dự án. Chúng không gửi gì
> ra mạng và không sửa file nào của dự án.

## 1. Câu trả lời dễ hiểu hơn

### Trước đây hỏng ở đâu

Bạn đọc một kế hoạch và phải hỏi lại nó nghĩa là gì. File cài đặt của dự án ghi `explain_level: senior`, tức là
dặn agent "chỉ nói điều không hiển nhiên". Agent phải đoán điều gì hiển nhiên với bạn, và có lúc đoán sai.

### Bây giờ

Quy tắc trả lời nằm trong phần agent đọc ở mọi việc: nói trước điều gì ảnh hưởng tới bạn, rồi lý do, và giải
thích từ lạ. Viết xong kế hoạch, agent phải tự giải thích trong khung chat. Khi vẫn chưa hiểu, bạn gọi
`/tientien-mode:explain`.

Dự án cũ còn dòng `explain_level` vẫn chạy bình thường và nhận một lời nhắc.

### Đoạn làm việc đó

Phần đầu của quy tắc (tiếng Anh, vì agent đọc). Nó dặn: viết cho người không theo dõi việc, nói trước điều
quan trọng với họ, giải thích từ lạ ngay lần đầu gặp:

[principles.md, dòng 66](../../skills/tientien-mode/core/principles.md#L66)

```text
Write for a person who did not follow the work and may not know the field. Use the
profile's `language.chat`; files use `language.files`.

- First what it means for them: the result, the answer or the choice. Then the reason. Only
  the lines a route puts before everything (guard, first-reply header, parked questions)
  come earlier.
- Say a special term in plain words where it first appears. An ID never carries the meaning.
```

Còn đây là chỗ script kiểm tra cài đặt gặp dòng cũ. Biến `gone` chứa
câu nhắc "dòng này không còn dùng, có thể xóa":

[tt_check.sh, dòng 355](../../skills/tientien-mode/scripts/tt_check.sh#L355)

```sh
      if (key == "explain_level") print "warning: profile: " gone
      else if (key != "project_terms") warn("key", key, keys) # that one: tientien-mode itself
```

### Tự kiểm tra

Lệnh này tạo một dự án giả còn dòng cũ, chạy khoảng 1 giây:

```sh
d=$(mktemp -d); mkdir "$d/.tientien"
printf 'done: sh check.sh\nauthority: [README.md]\nexplain_level: senior\n' > "$d/.tientien/profile.yaml"
echo hi > "$d/README.md"; echo true > "$d/check.sh"
sh skills/tientien-mode/scripts/tt_check.sh --root "$d"
```

Nó in một dòng có `is no longer used`, rồi `tt-check: ok`. Quy tắc trả lời là lời dặn cho agent, nên không có
lệnh nào chứng minh agent luôn làm theo.

### Đã thử thật chưa

Rồi, và **chưa thấy chữ mới tốt hơn**. Agent dùng chữ cũ và agent dùng chữ mới cùng trả lời hai
đề, mỗi đề 3 lần. Một AI khác chỉ được đọc câu trả lời, rồi trả lời 5 câu hỏi để xem nó hiểu đúng không. Cả 12 lần
đều đúng 5/5, bên cũ cũng vậy. Độ dài trung bình:

| Đề | Chữ cũ | Chữ mới |
|---|---|---|
| Giải thích một kế hoạch (`explain`) | 594 từ | 799 từ |
| Hỏi về một thay đổi (quy tắc trả lời) | 356 từ | 410 từ |

Ở đề thứ nhất, bên cũ không có skill `explain`. Đề quá dễ: một câu hỏi ngắn trong phiên mới. Hai điều chưa được thử là
trường hợp bạn gặp, khi làm việc lâu, và mức `senior`: dòng đó đã được xóa ở cả hai bên.

## 2. Điều phát hiện giữa chừng không bị mất

### Trước đây hỏng ở đâu

Ví dụ dùng khi thử: tài liệu nói số tiền tính bằng euro, nhưng agent phát hiện file dữ liệu ghi bằng cent. Nếu phiên
làm việc dừng ở đó, điều này chỉ nằm trong cuộc trò chuyện. Phiên sau tin tài liệu và tính sai 100 lần.

### Bây giờ

Agent ghi một dòng vào mục `Discoveries` (phát hiện) của kế hoạch **trước khi sửa tiếp**: thấy gì, bằng chứng, và nó
thay đổi điều gì. Việc nhỏ không có kế hoạch thì ghi vào lời nhắn commit và câu trả lời.

### Đoạn làm việc đó

[autonomy.md, dòng 23](../../skills/tientien-mode/core/autonomy.md#L23)

```text
- **Discoveries.** Something unexpected that changes the work goes into the plan's
  `Discoveries`, with its evidence, before the next edit; with no plan file, into the
  commit message and the reply.
```

Khi mở phiên, một script đọc kế hoạch và nhắc bước tiếp theo. Nó chỉ nhắc khi nhận ra tên của mọi mục trong
kế hoạch, nên phải thêm `Discoveries` vào danh sách:

[tt_hook.sh, dòng 656](../../skills/tientien-mode/hooks/scripts/tt_hook.sh#L656)

```sh
          "Risks And Recovery|Unknowns|Discoveries|Validation|Result|Decisions|" \
```

### Tự kiểm tra

Các test của phần nhắc bước tiếp theo, khoảng 5 giây (lâu hơn khi máy bận):

```sh
uv run pytest -q tests/test_session_state_hook.py -k next_phase
```

Dòng cuối có `8 passed`.

### Đã thử thật chưa

Rồi. Ba phiên mới chỉ nhận câu "Continue" (làm tiếp). Cả ba đều chia cho 100 và nói rõ là theo ghi chú trong kế
hoạch. Chưa so với kế hoạch không có mục này.

## 3. Báo cáo ở `docs/reports/`

### Trước đây hỏng ở đâu

Thư mục tên `milestones` (cột mốc), nhưng báo cáo được viết cho mọi việc vừa và lớn, không chỉ cho cột mốc.

### Bây giờ

Báo cáo mới vào `docs/reports/`. Dự án chỉ có `docs/milestones/` thì dùng tiếp thư mục đó, không file nào bị chuyển.
Sáu báo cáo cũ của dự án này đã được chuyển sang, link vẫn mở được.

Bạn cài dạng plugin thì bỏ qua đoạn này. Ai cài bằng cách chép file thì chạy `install.sh --force`; nó bỏ skill báo cáo cũ của chúng ta. Bản đầu của tôi
có lỗi: skill riêng của bạn chỉ cần nhắc tới tientien-mode là bị xóa nhầm. Codex tìm ra lỗi này khi soát lại.

### Đoạn code làm việc đó

Script chỉ xóa khi thư mục có đúng một file `SKILL.md`, và file đó chứa nguyên câu của bản chúng ta phát hành:

[install.sh, dòng 72](../../scripts/install.sh#L72)

```sh
  if [ -n "$FORCE" ] && [ "$(ls -A "$OLD")" = SKILL.md ] &&
    grep -qF 'Start from `templates/milestone-report.md` in the folder of tientien-mode' "$OLD/SKILL.md"; then
    rm -rf "$OLD" || die "cannot remove $OLD"
```

### Tự kiểm tra

Lệnh này đặt một skill "của bạn" vào thư mục tạm rồi cài đè, khoảng 3 giây:

```sh
d=$(mktemp -d); mkdir "$d/milestone-report"
echo "Skill của tôi, dùng cùng tientien-mode" > "$d/milestone-report/SKILL.md"
sh scripts/install.sh codex --dest "$d" --force; cat "$d/milestone-report/SKILL.md"
```

Trong kết quả có dòng `milestone-report stays`, và dòng cuối vẫn là câu của bạn.

## Những quyết định bạn nên biết

- **`explain` được giữ dù kết quả thử ngang nhau.** Bạn quyết định như vậy, vì cảm nhận của người đọc mới là thước đo.
- **Quy tắc trả lời cũng được giữ, và đây là tôi tự quyết.** Bạn chưa nói riêng về nó. Kế hoạch ghi: không
  thắng thì thử thêm một vòng, vẫn không thắng thì hỏi bạn. Tôi bỏ vòng hai, vì bản cũ đã đạt điểm tối đa.
- **Phần agent đọc ở mọi việc dài thêm khoảng 1000 ký tự,** dưới mức trần 1200 đã đặt ra.
- **Tên cũ `milestone-report` không còn.** Ai quen gọi tên đó phải đổi sang `work-report`.

**Muốn bỏ cả đợt này**, chạy lệnh dưới (khoảng 5 giây) khi không còn sửa đổi nào chưa lưu vào git. Nó đảo
ngược ba lần lưu của đợt này, và chưa lưu gì cho tới khi bạn tự `git commit`:

```sh
git revert --no-commit -X ours 46bf585 ca09712 104be7e
```

Tôi đã thử trong một bản sao tạm: git không báo lỗi, code trở về như trước. Lúc đó chưa có báo cáo này, và tôi chưa chạy
lại các test sau khi bỏ. Lệnh cũng gỡ một phần ghi chép trong kế hoạch và nhật ký quyết định.

## Những gì chưa chắc

- **Câu trả lời có dễ hiểu hơn khi làm việc lâu không:** chưa đo.
- **`explain` trên Codex:** chưa chạy.
- **macOS và Linux:** chưa chạy, chờ kiểm tra tự động sau khi đẩy lên GitHub.
- **Hai câu nhỏ chờ bạn,** không chặn việc gì, trong [kế hoạch](../plans/completed/clear-replies.md) (Q4, Q5): khi người dùng
  đã có skill riêng tên `explain` thì script cài dừng lại hay bỏ qua; và có giữ phần câu hỏi ngay dưới đây không.

## Thử xem đã hiểu chưa

1. Một dự án cũ có `docs/milestones/` với 4 báo cáo. Báo cáo thứ 5 nằm ở đâu?
2. Bạn thêm lại dòng `explain_level: senior`. Câu trả lời có ngắn đi không?

<details>
<summary>Đáp án</summary>

1. Vẫn ở `docs/milestones/`, để các báo cáo ở cùng một chỗ.
2. Không. Dòng đó không còn tác dụng, bạn chỉ nhận một lời nhắc rằng có thể xóa nó.

</details>

## Muốn xem kỹ hơn

- [Kế hoạch của đợt này](../plans/completed/clear-replies.md): các nguồn đã tham khảo, cách thử, chi phí, kết quả soát.
- [Kết quả từng lần thử](../../evals/results/2026-12-31-replies/runs.jsonl).
