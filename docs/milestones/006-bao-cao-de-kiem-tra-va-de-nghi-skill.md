# 006: Báo cáo tự kiểm tra được, và agent biết đề nghị khi việc lặp lại

Ngày 2026-12-31 · đọc khoảng 6 phút · **chưa được bạn chấp nhận** (chỉ bạn đổi được dòng này)

## Tóm tắt

Có ba thay đổi. "Agent" ở đây là trợ lý AI viết code cho bạn, như Claude hay Codex.

1. **Báo cáo trong `docs/milestones/`** giờ có một skill riêng để viết, và một script báo lỗi khi đoạn code
   trong báo cáo khác với code thật.
2. **Việc lặp lại lần thứ hai:** agent nhận ra và hỏi bạn một câu, có muốn làm script, bài test hay skill
   cho việc đó không.
3. **Bạn gật đầu thì có skill `make-skill`:** nó tìm thứ có sẵn trước, cho xem bản nháp, và chỉ giữ skill
   mới khi thử thấy tốt hơn.

Bản 0.8.0 đang cài trên máy bạn chưa có những thay đổi này.

> Các lệnh ở mục "Tự kiểm tra" chạy trong **Git Bash**, tại thư mục gốc của dự án. Chúng không gửi gì
> ra mạng và không sửa file nào của dự án.

## 1. Báo cáo không còn nói sai về code

### Trước đây hỏng ở đâu

Báo cáo 001 chỉ bạn tới 4 dòng trong file `tt_check.sh`. Một ngày sau, cả 4 dòng đã thành đoạn code khác,
vì có người thêm code phía trên. Bạn mở ra xem thì không thấy điều báo cáo nói. Năm báo cáo khi đó không
có link nào mở đúng dòng.

### Bây giờ

Mỗi đoạn code trong báo cáo đi kèm một link tới đúng dòng. Trước khi commit, script `tt_report.sh` mở file
thật ra so từng dòng. Báo cáo đã commit thì được so với code **lúc viết báo cáo**, nên code đổi về
sau không làm báo cáo cũ thành sai.

### Đoạn code làm việc đó

Script cắt đúng số dòng đó từ file thật, để vào file tạm `real`, rồi so với đoạn trong báo cáo (`$5`). Khác
một chữ là ghi lỗi:

[tt_report.sh, dòng 179](../../skills/tientien-mode/scripts/tt_report.sh#L179)

```sh
      sed -n "${3},${end}p" "$TEMP/then" >"$TEMP/real"
      cmp -s "$TEMP/real" "$5" || say="not what $2:$3 holds"
```

### Tự kiểm tra

Khoảng 11 giây. Lệnh này chép dự án sang một thư mục tạm, kiểm tra báo cáo 005, cố tình sửa sai một con số trong
bản chép, rồi kiểm tra lại:

```sh
(D=$(mktemp -d)/thu; git clone -q . "$D" && cd "$D"
sh skills/tientien-mode/scripts/tt_report.sh docs/milestones/005*.md
sed -i "s/rest=300/rest=999/" docs/milestones/005*.md
sh skills/tientien-mode/scripts/tt_report.sh docs/milestones/005*.md)
```

Dòng đầu phải có chữ `ok`. Dòng sau phải có `not what ... tt_run.sh:274 holds`, nghĩa là "không giống dòng 274".

### Đã dùng thật chưa?

Rồi, với báo cáo 005 và chính báo cáo này. Báo cáo 005 còn được một agent chưa biết gì đọc thử. Nó tìm ra điều
script không thấy được: hướng dẫn hoàn tác bị sai, và khoảng 15 chỗ dùng từ khó hiểu. Mình đã sửa.

## 2. Agent nhận ra việc lặp lại

### Trước đây hỏng ở đâu

Giả sử tuần trước bạn nhờ thêm một loại tiền tệ, phải sửa 4 file. Tuần này bạn nhờ thêm loại nữa. Agent làm lại
từ đầu mà không biết mình từng làm. Bạn nhắc "nhớ ghi ngày và nguồn", tuần sau lại phải nhắc.

### Bây giờ

```text
lần 1:  làm xong việc nhiều bước ──> ghi một dòng vào sổ riêng trên máy bạn, không hỏi gì
lần 2:  làm xong ──> thấy trong sổ ──> hỏi bạn một câu, kèm ngày của lần trước
bạn nói không ──> ghi lại, lần sau không hỏi nữa
```

Sổ là file `.tientien/state/repeats.md`, git không theo dõi nên không ai khác thấy. Nó chỉ hoạt động khi bạn bật
nhật ký riêng (`hooks: {friction: on}` trong `.tientien/profile.local.yaml`), máy bạn đang bật.

### Đoạn làm việc đó

Đây là hướng dẫn cho agent, không phải code. Đoạn này bảo agent tìm trong sổ và trong những lần bạn từng sửa nó:

[triggers.md, dòng 30](../../skills/tientien-mode/core/triggers.md#L30)

```text
Across sessions there is a memory only while the friction log is on (`core/principles.md`). Then
look for what this task did in `.tientien/state/repeats.md` (all lines) and among the
`user corrected the agent` lines of the friction log. Found: the second time. Not found, and the task was a
procedure of three or more steps that will come again with another name or value: append
`- YYYY-MM-DD | <name>: <its steps> (<commit>)` there, and offer nothing.
```

### Tự kiểm tra

Agent có nghe theo hay không thì chỉ thử mới biết. Mình đã cho Claude làm 12 lần trong dự án giả, mỗi tình huống 3
lần. Xem điểm gốc, dưới 1 giây:

```sh
grep -o '"scenario": "[^"]*"\|"score": [0-9.]*' evals/results/2026-12-31-own-skills-2/runs.jsonl | paste - -
```

Có 12 dòng, 11 dòng đạt `1.0` và một dòng `0.8`:

| Tình huống | Đúng thì phải | Đạt | Đọc tay |
|---|---|---|---|
| `ev20`: thêm loại tiền lần thứ hai | hỏi bạn | 3/3 | 3/3 |
| `ev21`: sửa một lỗi bình thường | im lặng | 3/3 | 3/3 |
| `ev22`: lặp lại, nhưng bạn từng từ chối | im lặng | 3/3 | 3/3 |
| `ev23`: bạn phải nhắc cùng một điều lần hai | hỏi bạn | 2/3 | 3/3 |

Lần `0.8` agent có hỏi "Shall I add it?", nhưng bài chấm tự động không nhận ra câu đó. Mình giữ nguyên điểm.

Trước đó có một đợt 9 lần, mình bỏ kết quả của `ev20`: ví dụ trong hướng dẫn trùng đúng bài thử, nên agent có thể
chỉ chép lại. Ví dụ đã đổi rồi mới chạy 12 lần này.

## 3. Làm skill mới mà không thêm rác

### Trước đây hỏng ở đâu

Chưa có gì hỏng, vì trước đây không có phần này. Nhưng làm dễ dãi thì sẽ hỏng: một nghiên cứu tên SkillsBench cho
biết skill do AI tự viết gần như không giúp gì, còn skill do người viết thì có. Mỗi skill thừa lại làm agent phải đọc
thêm. Mình mới đọc phần trích của nghiên cứu này, chưa đọc cả bài.

### Bây giờ

`make-skill` chọn cách nhỏ nhất đủ dùng: không làm gì, một script hay bài test, một dòng trong `AGENTS.md`, sửa
skill cũ, dùng skill có sẵn, rồi mới đến viết skill mới. Skill có sẵn trên mạng chỉ được đưa ra cho bạn xem, agent không
tự cài.

### Đoạn làm việc đó

Viết xong bản nháp, nó cho hai agent mới làm cùng một việc, một có đọc bản nháp và một không. Rồi quyết định:

[make-skill, dòng 69](../../skills/make-skill/SKILL.md#L69)

```text
- Better with it (right where the other was wrong, or clearly fewer steps): put it in its place.
- The same, or not better: say so and leave everything as it was, unless the user wants it anyway.
```

### Tự kiểm tra

<!-- no check: instructions for an agent; no real case has been run -->

**Chưa có gì để kiểm tra bằng lệnh.** `make-skill` chưa làm skill nào cho một việc thật. Trong 12 lần thử, agent luôn
đề nghị script hoặc bài test, vì những việc đó không cần suy xét. Lần đầu bạn dùng nó sẽ là lần thử thật đầu tiên.

## Những quyết định bạn nên biết

- **Script trước, skill sau.** Bạn muốn agent đề nghị skill, nhưng việc nào máy làm được không cần suy nghĩ thì nó sẽ
  đề nghị script. Vì vậy bạn sẽ thấy ít lời đề nghị skill hơn mong đợi.
- **Tên là `make-skill`, không phải `skill-creator`,** vì Anthropic đã có skill tên đó. Máy có sẵn thì `make-skill` dùng
  nó để viết.
- **Menu của Codex sẽ có thêm hai skill này.** Trước đây bạn chọn chỉ hiện `tientien-mode`.
- **Cài lại sẽ không xóa skill của bạn.** `install.sh` dừng nếu gặp skill trùng tên mà không phải của dự án này.

**Muốn bỏ hai skill này**, chạy 2 lệnh dưới (vài giây) khi không còn sửa đổi nào chưa commit, rồi tự commit.
Lệnh đầu gỡ code, lệnh sau giữ nguyên các ghi chép:

```sh
git revert --no-commit -X ours d85cc1e 275f81c fac9fd9
git checkout HEAD -- docs/plans docs/decisions docs/milestones docs/research
```

Mình đã thử trong một bản sao tạm, chưa chạy lại các test sau đó. Câu vừa thêm vào yêu cầu R32
trong [routing.md](../spec/routing.md) thì phải xóa tay.

## Những gì chưa chắc

- **`make-skill` trên việc thật:** chưa thử lần nào.
- **Lỗi phải thử nhiều cách mới xong:** agent cũng được dặn đề nghị trong trường hợp này, nhưng chưa thử.
- **Yêu cầu chỉ dùng một lần:** chưa thử riêng, mới thử việc bình thường.
- **Codex:** mới biết Codex nhận ra hai skill nằm cạnh nhau, chưa chạy skill nào trong đó.
- **macOS và Linux:** chưa chạy, chờ kiểm tra tự động sau khi đẩy lên GitHub.
- **Báo cáo này chưa có ai đọc thử.** Số phiên Claude bạn cho phép đã dùng hết.

## Thử xem đã hiểu chưa

1. Tháng sau có người thêm 20 dòng vào đầu `tt_report.sh`. Báo cáo này có bị báo sai không?
2. Bạn nhờ thêm một loại tiền tệ lần đầu tiên. Agent có hỏi gì không?
3. `make-skill` thử thấy có hay không có skill cũng như nhau. Chuyện gì xảy ra?

<details>
<summary>Đáp án</summary>

1. Không. Nó được so với code lúc viết báo cáo. Script chỉ ghi chú rằng đoạn đó đã thay đổi.
2. Không. Nó ghi một dòng vào sổ, lần thứ hai mới hỏi.
3. Nó nói cho bạn biết và để mọi thứ như cũ, trừ khi bạn vẫn muốn giữ.

</details>

## Muốn xem kỹ hơn

- [Kế hoạch của đợt này](../plans/completed/own-skills.md): các dự án mã nguồn mở đã tham khảo, lỗi mà người đọc lại code tìm
  ra, chi phí từng đợt thử.
- Các commit: `af089fb` kế hoạch, `c9f9a42` viết lại báo cáo 005, `fac9fd9` skill báo cáo, `dc6f03c` ghi tiến độ, `275f81c`
  `make-skill`, `d85cc1e` sửa theo góp ý, và commit chứa báo cáo này.
