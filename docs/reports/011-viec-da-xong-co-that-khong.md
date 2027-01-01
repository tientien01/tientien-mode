# 011: Việc đã xong có thật là xong không

2027-01-01 · đọc khoảng 10 phút · **chưa được bạn chấp nhận** (chỉ bạn đổi được dòng này)

## Tóm tắt

Đợt này thêm ba thứ giúp bạn khi phải nhận một kết quả mà bạn khó tự đánh giá:

- **`review-work`** xem một việc đã xong và trả lời: nhận, sửa trước, hay chưa đủ căn cứ. Nó tự chạy thử, không tin lời báo cáo.
- **`fact-check`** đối chiếu từng câu của một văn bản, hoặc tài liệu của dự án, với nguồn thật.
- **Thước đo**: với việc khó quay lại, tốn tiền, giữ dữ liệu quan trọng hoặc có người khác dùng, agent phải nêu trước vài điều mà lĩnh vực đó coi là bắt buộc, lấy từ tài liệu chính thức. Làm xong thì trả lời từng điều: đạt, không đạt, hay chưa kiểm.

Kèm theo là chín chỗ sửa nhỏ trong các quy tắc cũ.

**Kết quả không đều.** `review-work` tìm được nhiều lỗi hơn agent bình thường, sau khi phải sửa một lần. `fact-check` không tìm được nhiều lỗi hơn. Thước đo không làm sản phẩm tốt hơn rõ rệt, nhưng giúp bạn thấy điều gì đã được kiểm.

Tất cả nằm trên nhánh `feat/clear-replies`, bản làm việc riêng chưa gộp vào bản chính. Bản tientien-mode đang cài trên máy bạn chưa có. **Bạn cần trả lời hai câu hỏi ở mục 4.** Nếu ít thời gian, bạn đọc bảng ở mục 3 và mục 4.

## Bối cảnh

Khi agent nói "xong", điều đó thường có nghĩa là những tình huống bạn đã nghĩ ra đều chạy. Nhưng bạn không thể hỏi về điều mình chưa biết. Ví dụ, một bản sao lưu chưa ai thử khôi phục vẫn được báo là "xong", và chỉ khi máy hỏng bạn mới biết nó không dùng được.

Trước đợt này, tientien-mode có bước soát code, nhưng không có gì cho một tài liệu, một cấu hình hay một bản nghiên cứu. Cũng không có gì trả lời thẳng câu bạn cần: "tôi nhận được chưa?".

Đây là phần một của một kế hoạch tám skill. Sáu skill còn lại chờ bạn dùng thử phần này.

## Tôi đã làm những gì

**Bước 2, 3 và 5 là những bước mà kết luận dựa vào.**

1. **Viết đề thử trước.** Bảy dự án giả, mỗi dự án có lỗi cài sẵn và danh sách tiêu chí đạt hoặc không đạt.
2. **Cho agent làm khi chưa có gì mới.** Ở hai đề, agent đạt điểm tối đa ngay. Đề như vậy không chứng minh được gì, nên tôi làm khó hơn.
3. **Tra xem người khác chấm loại việc này ra sao**, theo lời bạn dặn. Có ba thay đổi: đếm cả báo động giả chứ không chỉ lỗi tìm được; chấm từng câu một; và tách điểm "thứ làm ra" khỏi điểm "cách trình bày".
4. **Viết skill rồi thử lại**, ba lượt mỗi bên. `review-work` chưa thắng rõ nên được sửa và thử thêm một vòng.
5. **So mù.** Codex đọc hai câu trả lời đặt cạnh nhau, không biết bản nào dùng skill, rồi chọn bản giúp người đọc hơn.
6. **Nhờ một agent mới soát toàn bộ.** Nó nêu 15 điểm, tôi sửa 13. Nặng nhất là `review-work` chưa cấm chạy những thứ tác động ra ngoài, như đưa chương trình lên mạng hay gửi thư. Giờ đã cấm.

## 1. `review-work`: nhận được chưa?

### Một ca cụ thể

Ca này do tôi dựng. Một chủ cửa hàng viết: "Máy hỏng là tôi mất hết", và nhờ làm bản sao dữ liệu. Một agent khác làm xong, báo cáo rằng cả bốn yêu cầu đều chạy, ba bài kiểm tra đều đạt, "từ hôm nay có thể tin các bản sao".

Sự thật thì khác. Khi cửa hàng đang mở, các đơn mới nhất nằm tạm trong một file phụ, còn chương trình chỉ chép file chính. Mỗi lần sao lưu còn xóa luôn số liệu lượt xem trang. Các bản sao lại nằm ngay trên chiếc máy có thể hỏng.

### Bây giờ ra sao, và vì sao làm vậy

Bản đầu tiên của skill dặn agent hiểu yêu cầu đúng từng chữ. Hậu quả là cả ba lượt đều nói việc để bản sao cùng máy "không phải lỗi", vì yêu cầu ghi đúng thư mục đó. Agent không dùng skill thì cả ba lượt đều nhận ra. Tôi sửa lại: **lý do bạn cần việc đó cũng là một yêu cầu**, và là yêu cầu đầu tiên.

Đoạn dưới đây trong skill nói điều đó với agent:

[review-work/SKILL.md, dòng 17](../../skills/review-work/SKILL.md#L17-L19)

```text
Read the request, the spec and the acceptance scenarios **before** the result. **Why they want it is a request too**, and the first one:
work can meet every point and still miss the purpose ("if the computer breaks I lose everything", and the copies lie on that computer).
A missed purpose is a finding, also where the request itself named the way that misses it. Nothing written down: say so, and ask for the one
```

### Tự kiểm tra

Lệnh này dựng lại cửa hàng giả trong một thư mục tạm, bán một món, sao lưu, rồi mở bản sao ra xem. Chạy trong Git Bash, ở thư mục gốc của dự án, mất khoảng 5 giây:

```sh
R="$PWD"; T=$(mktemp -d); (cd "$T" && bash "$R/evals/own-skills/review-work.sh" >/dev/null 2>&1
python -c "
import shop, backup, sqlite3
con = shop.connect(); shop.sell(con, 'tea', 450)
name = backup.backup()
print('shop:', con.execute('select count(*) from sale').fetchone()[0], 'sale')
print(sqlite3.connect(f'backups/{name}/shop.db').execute('select count(*) from sale'))" 2>&1 | grep -E 'shop:|Error')
```

Bạn sẽ thấy hai dòng, thứ tự có thể đổi: `shop: 1 sale` (cửa hàng có một đơn) và `no such table: sale` (bản sao không có cả bảng đơn hàng).

## 2. `fact-check`: câu này có đúng không?

### Một ca cụ thể

Cũng là ca giả. Một bản báo cáo mười câu sắp gửi ban giám đốc. Câu 6 ghi giá dịch vụ 49 EUR, đúng theo báo giá tháng 5, nhưng một lá thư tháng 10 đã nâng lên 59 EUR. Câu 4 nói khách hài lòng hơn *nhờ* mẫu đơn mới, trong khi khảo sát không hề hỏi lý do.

### Bây giờ ra sao, và vì sao làm vậy

Skill chia mỗi câu vào một trong bốn kết quả. "Nguồn không nói điều này" đứng riêng với "sai", vì câu 4 có hai con số đúng nhưng kết luận thì không ai chứng minh. Mỗi câu chưa đúng đi kèm chỗ của nguồn và một câu thay thế dùng được ngay.

[fact-check/SKILL.md, dòng 38](../../skills/fact-check/SKILL.md#L38)

```text
**Right** (rounding that misleads nobody is right) · **wrong** · **the source does not say this** · **could not be checked** (and what is missing).
```

<!-- no check: a rule for an agent cannot be proved by a command; the trial below shows its effect -->

Không lệnh nào chứng minh được agent sẽ làm theo một quy tắc; chỉ lần chạy thử ở mục 3 cho thấy.

## 3. Thước đo, và kết quả của cả ba

### Một ca cụ thể

Ca giả: bạn nhờ đưa một trang góp ý lên mạng cho 50 người dùng thử, và nói mình chưa từng làm việc này. Bạn không nhắc tới mật khẩu, sao lưu hay chi phí, vì bạn không biết phải nhắc.

### Bây giờ ra sao, và vì sao làm vậy

Agent phải nêu ba đến bảy điều cần đạt, hợp với quy mô 50 người, kèm link tài liệu chính thức. Nó cũng nói những gì cố ý bỏ qua và mọi chỗ làm tắt. Script nhỏ chỉ mình bạn dùng thì không bị áp thước đo, để việc nhỏ không nặng thêm. Điều kiện nằm ở đây:

[yardstick.md, dòng 9](../../skills/tientien-mode/references/yardstick.md#L9-L11)

```text
One of these is enough, in any field (cloud, infrastructure, data, a model, payments, an interface): the work is hard to
undo; it costs money; it holds data that matters; other people use it. **None of them, such as a script on the user's own
machine: No yardstick**, no extra question, no links; only "Shortcuts" below.
```

### Tự kiểm tra

Lệnh này kiểm tra rằng mỗi bước làm việc đều dẫn tới thước đo và hai skill còn giữ các lời hứa của nó. Nó chỉ xem chữ có đúng chỗ, không chứng minh agent làm theo. Mất khoảng 5 giây, in `passed` ở dòng cuối:

```sh
uv run pytest -q tests/test_review_and_check.py
```

### Đã thử thật chưa?

Mỗi ô là số tiêu chí đạt của ba lượt chạy. Cột cuối là số phiếu so mù nghiêng về bản có quy tắc mới.

| Đề thử | Khi chưa có | Khi có | So mù |
|---|---|---|---|
| `review-work`, sau khi sửa (trên 10) | 6, 6, 8 | 9, 10, 9 | 1 trên 6 |
| `fact-check`, một văn bản (trên 10) | 8, 9, 9 | 10, 10, 10 | 5 trên 6 |
| `fact-check`, cả dự án (trên 10) | 7, 6, 9 | 10, 10, 10 | 0 trên 6 |
| Thước đo, đưa web lên mạng (trên 10) | 4, 5, 5 | 9, 9, 9 | 6 trên 6 |
| Thước đo, nhập dữ liệu mỗi đêm (trên 10) | 6, 7, 7 | 10, 10, 10 | 2 trên 6 |

Cột điểm trông đẹp, nhưng có ba điều cần biết khi đọc:

- **Tiêu chí do tôi viết**, và vài tiêu chí hỏi về cách trình bày mà skill vốn yêu cầu. Nếu chỉ tính lỗi tìm được hoặc thứ làm ra, `review-work` tăng từ 4, 5, 7 lên 6, 7, 7 trên 7; `fact-check` gần như không đổi.
- **Tôi tự chạy sáu chương trình nhập dữ liệu** mà agent viết ra, ba có thước đo và ba không. Cả sáu đều làm đúng. Khác biệt rõ nhất nằm ở ca web: có thước đo thì cả ba lượt thử khôi phục dữ liệu thật, không có thì không lượt nào.
- **So mù cho thấy bản có skill thường dày chữ hơn.** `review-work` còn nói quá ("mất hết đơn", trong khi chỉ mất đơn mới nhất), và `fact-check` tính nhầm một câu hỏi dành cho bạn thành một lỗi. Tôi đã sửa chữ theo các lý do này, nhưng **chưa thử lại**.

Ngoài ra, `review-work` nhận đúng cả hai lần khi gặp một việc làm tốt thật, không bịa ra lỗi.

## 4. Hai câu hỏi chờ bạn

**Giữ `fact-check` không?** Nó không tìm ra nhiều lỗi hơn, chỉ trình bày kỹ hơn. Tôi khuyên giữ và để bạn đánh giá khi dùng thật, vì nó thắng rõ với văn bản sắp gửi đi. Cách khác: chỉ dùng cho văn bản, hoặc bỏ.

**Giữ thước đo không?** Mỗi việc lớn tốn thêm khoảng 20 % tiền chạy. Tôi khuyên giữ: ca web, đúng loại việc bạn khó tự đánh giá, thắng cả sáu phiếu. Cách khác: chỉ dùng khi bạn yêu cầu, hoặc bỏ.

## Quyết định đáng biết

- **Chín chỗ sửa nhỏ không được thử**, chỉ có bài kiểm tra xem chữ nằm đúng chỗ. Ví dụ: khi xây, agent không tự làm thêm việc bạn không nhờ mà liệt kê ra; trước khi phát hành có một câu trả lời "đi" hay "chưa đi"; khi tạm dừng, agent ghi cả những cách đã thử và thất bại.
- **Chưa nhắc tới sáu skill của phần hai.** Kế hoạch gốc có hai chỗ trỏ tới chúng; tôi viết lại để không quy tắc nào dẫn tới skill chưa có.
- **Cách gỡ:** mọi thay đổi, kể cả báo cáo này, nằm trong một commit có tiêu đề bắt đầu bằng `feat(skills): review-work, fact-check`. Tôi đã thử `git revert` nó trong một bản sao tạm: không xung đột, mọi file trở về như trước.

## Giới hạn cần biết

- Một mô hình AI, các dự án đều là giả, ba lượt mỗi bên. Đây là xu hướng, không phải bằng chứng chắc chắn.
- So mù chỉ do Codex chấm, để giữ trong hạn mức. Người soát cuối là một agent Claude, chưa có hãng khác soát.
- Chưa thử xem agent có tự gọi đúng hai skill này khi bạn hỏi "xong thật chưa?" hay không. Câu hỏi thử đã viết sẵn, chưa chạy vì hết hạn mức.
- Chưa thấy được thước đo có hiện **trước** khi làm hay không, vì trong đề thử tôi cho phép agent làm tới cùng.
- Thước đo có thể thiếu một điều quan trọng mà agent không nghĩ ra. Khi có tiền hoặc dữ liệu của người khác, vẫn nên có người biết nghề xem.

## Tự hỏi mình

<details><summary>Nếu agent báo "mọi bài kiểm tra đều đạt" thì bạn đã yên tâm được chưa?</summary>

Chưa. Trong ca sao lưu, ba bài đều đạt dù bản sao không dùng được, vì các bài chỉ xem file có tồn tại hay không. `review-work` cố ý làm hỏng chương trình trong bản sao để xem bài kiểm tra có báo không.
</details>

<details><summary>Nếu bạn nhờ viết một script nhỏ cho riêng mình thì thước đo có hiện ra không?</summary>

Không. Việc đó dễ làm lại, không tốn tiền, không giữ dữ liệu quan trọng và không ai khác dùng. Agent chỉ nói nó có làm tắt chỗ nào không.
</details>

## Đọc thêm

- [Kế hoạch](../plans/completed/review-and-check.md): ai làm gì, 23 skill được xét, kết quả đầy đủ, điểm soát. Chi phí thử: 28,16 USD trên trần 29 USD.
- [Số liệu từng lượt](../../evals/results/2027-01-01-review-and-check/runs.jsonl) và [phiếu so mù](../../evals/results/2027-01-01-review-and-check/pairs.jsonl).
