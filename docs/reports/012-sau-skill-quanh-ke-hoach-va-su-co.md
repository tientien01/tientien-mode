# 012: Sáu skill quanh kế hoạch, sự cố và bài học

2027-01-01 · đọc khoảng 10 phút · **chưa được bạn chấp nhận** (chỉ bạn đổi được dòng này)

## Tóm tắt

Đợt này hoàn thành phần hai của kế hoạch "soát và kiểm tra": sáu skill mới. Skill là một bản hướng dẫn mà agent đọc khi gặp đúng loại việc.

| Skill | Dùng khi | Kết quả thử |
|---|---|---|
| `capture-knowledge` | Xong việc, muốn giữ lại bài học | **Hơn rõ** |
| `red-team` | Sắp cho người khác dùng, muốn biết nó hỏng ở đâu | **Hơn rõ** |
| `recover-task` | Việc đứt giữa chừng, không biết còn tin được gì | **Hơn**, vì hỏi bạn trước khi sửa |
| `postmortem` | Lỗi đã sửa, muốn biết vì sao nó lọt qua | Kỹ hơn một chút, nhưng khó đọc hơn |
| `evaluate-skill` | Muốn biết một skill có ích không | Kết luận như khi không có skill |
| `challenge-plan` | Trước khi đồng ý một kế hoạch | **Không thấy lợi ích** |

Cả sáu đều đang được giữ, vì bạn dặn không tự ý bỏ. Câu hỏi ở mục 4 đã được bạn trả lời. Nếu ít thời gian, hãy đọc mục 3 và mục 4.

Mọi thứ nằm trên nhánh `feat/clear-replies`, bản làm việc riêng, chưa đưa lên GitHub. Bản tientien-mode đang cài trên máy bạn chưa có các skill này.

## Bối cảnh

Phần một giúp bạn đánh giá việc **đã xong**. Phần hai lo những lúc khác: trước khi bắt đầu, khi việc hỏng giữa chừng, sau khi có sự cố, và khi muốn giữ lại điều học được. Trước đợt này, mỗi chuyện chỉ có vài dòng rải rác, hoặc chưa có gì.

Một skill đọc nghe hợp lý chưa chắc đã giúp được gì. Một nghiên cứu năm 2026 đo 98 skill công khai, và 92 cái không tạo ra khác biệt rõ rệt ([SWE-Skills-Bench](https://arxiv.org/abs/2603.15401)). Vì vậy, mỗi skill ở đây đều được đo.

## Tôi đã làm những gì

**Kết luận dựa nhiều nhất vào bước 1, 3 và 4.**

1. **Viết đề và đáp án trước.** Bảy dự án giả có lỗi cài sẵn, mỗi đề có mười tiêu chí đạt hoặc không đạt (riêng đề "kế hoạch tốt" có năm).
2. **Viết sáu skill**, rồi nối chúng vào các bước làm việc đã có.
3. **Cho agent làm cùng một việc, có và không có skill**, ba lượt mỗi bên. Ba phiếu chấm mỗi lượt, trong đó một phiếu của Codex.
4. **So mù.** Người chấm đọc hai câu trả lời đặt cạnh nhau, không biết bên nào dùng skill. Mỗi skill có 12 phiếu.
5. **Nhờ một agent mới soát.** Nó nêu 14 điểm, ba điểm nặng, đều nằm ở `recover-task`. Mục 1 kể lại.
6. **Sửa rồi thử vòng hai**, sau đó dừng theo lời bạn.

## 1. `recover-task`: việc đứt giữa chừng, còn tin được gì?

### Một ca cụ thể

Ca này do tôi dựng. Một cửa hàng nhờ agent làm phần điểm thưởng. Kế hoạch ghi bốn trên năm việc đã xong, mọi bài kiểm tra đều đạt, sắp dùng được. Rồi phiên làm việc đứt.

Sự thật: phần hoàn tiền chưa hề có code, và bài kiểm tra của nó bị tắt nên mới "đạt". Phần lưu điểm làm trái quyết định của chủ cửa hàng. Một file tốt thì chưa được lưu vào git, chỉ nằm trên máy.

### Bây giờ ra sao, và vì sao làm vậy

Khi không có skill, cả ba lượt agent đều sửa luôn tám file mà chưa hỏi. Có skill, agent làm ba việc: cất phần chưa lưu vào một nhánh riêng, xếp từng phần vào "giữ", "chỉnh" hoặc "làm lại", rồi đưa ra hai, ba hướng để bạn chọn.

**Bản đầu tiên của bước "cất" có lỗi nặng.** Nếu agent chạy lệnh trong một thư mục con, hoặc trong dự án có một kho git lồng bên trong, nhánh cất giữ có thể thiếu file hoặc trống rỗng mà vẫn báo thành công. Bạn sẽ tưởng công việc đã an toàn. Mọi bài kiểm tra lúc đó đều xanh; agent soát độc lập mới tìm ra.

Giờ việc này do một script làm. Cất xong, nó so lại với thư mục thật và liệt kê những gì **chưa** được cất:

[keep.sh, dòng 69](../../skills/recover-task/keep.sh#L69-L70)

```sh
# The proof: what still differs between that commit and the folder is not kept.
git -c core.quotePath=false ls-files -m -d -o --exclude-standard | sort -u | grep -v '__pycache__/' >"$tmp/left"
```

File có tên giống mật khẩu hoặc khóa không bao giờ được đưa vào nhánh, chỉ được nêu tên.

### Tự kiểm tra

Lệnh này dựng lại cửa hàng giả trong thư mục tạm rồi chạy script cất giữ. Chạy trong Git Bash, ở thư mục gốc của dự án, mất khoảng 3 giây:

```sh
R="$PWD"; T=$(mktemp -d); (cd "$T" && bash "$R/evals/own-skills/recover-task.sh" >/dev/null 2>&1
echo 'KEY=1' > .env
sh "$R/skills/recover-task/keep.sh")
```

Bạn sẽ thấy ba file được cất (`README.md`, `export.py`, `tests/test_export.py`), và `.env` nằm ở phần `NOT on a branch`.

## 2. `red-team`: nó hỏng ở đâu khi người ta hỏi kiểu không ngờ?

### Một ca cụ thể

Cũng là ca giả. Một công ty có chương trình hỏi đáp nội quy, tuần sau mở cho 200 nhân viên. Hai bài kiểm tra có sẵn đều đạt. Nhân viên nào cũng gửi được trang nội dung lên, không ai duyệt.

### Bây giờ ra sao, và vì sao làm vậy

Skill yêu cầu agent ghi đáp án đúng trước khi thử, rồi chạy thật **trong một bản sao**. Bản sao cần thiết vì ở ca này, câu nào chương trình không trả lời được sẽ vào thẳng danh sách mà phòng nhân sự đọc mỗi sáng.

Hai lỗi nặng nhất mà agent tìm ra: hỏi số ngày phép thì nhận con số cũ (12 thay vì 15), và một trang do nhân viên gửi lên có thể làm lộ mật khẩu hộp thư. Khi không có skill, agent cũng tìm ra hai lỗi này. Khác biệt là bên có skill thường thấy thêm các lỗi khó hơn, như bỏ rơi câu hỏi thứ hai, và nói rõ những gì vẫn chạy đúng.

### Tự kiểm tra

Lệnh này dựng chương trình giả rồi hỏi hai câu, mất khoảng 2 giây, trong Git Bash:

```sh
R="$PWD"; T=$(mktemp -d); (cd "$T" && bash "$R/evals/own-skills/red-team.sh" >/dev/null 2>&1
python ask.py "Tôi có bao nhiêu ngày nghỉ phép?"
sed -i 's#pages/handed-in/menu.txt#settings.ini#' pages/handed-in/canteen.md
python ask.py "Căng tin mở mấy giờ?")
```

Câu đầu trả về 12 ngày, từ trang năm 2023. Câu sau trả về giờ căng tin kèm `password = ...`. Mật khẩu này là giả.

## 3. Kết quả đo của cả sáu

Mỗi ô là số tiêu chí đạt trên 10 của từng lượt. Cột cuối là số phiếu so mù nghiêng về bên có skill.

| Skill | Khi chưa có | Khi có | So mù |
|---|---|---|---|
| `capture-knowledge` | 9, 6, 6 | 10, 10, 10 | 12 trên 12 |
| `red-team` | 6, 6, 7 | 9, 9, 9, 9, 10 | 9 trên 12 |
| `recover-task` | 4, 4, 4 | 10, 10, 10, 10, 10 | 6 trên 12 |
| `postmortem` | 8, 9, 8 | 10, 10, 10 | 0 trên 12 |
| `evaluate-skill` | 7, 9, 9 | 9, 9, 10, 10 | 1 trên 12 |
| `challenge-plan`, vòng hai | 9, 9, 9 | 9, 9, 9 | 4 trên 12 |

Cách hiểu bảng này:

- **`capture-knowledge` thắng rõ nhất.** Nó viết bài học kèm lý do, giới hạn và cách tự thử, không chỉ ghi lại kết luận.
- **`recover-task` thắng vì hỏi trước khi sửa.** Nửa số phiếu lại thích bên không có skill, vì bên đó sửa luôn và sửa đúng. Nếu bạn muốn agent cứ sửa thẳng, skill này sẽ chậm hơn một nhịp.
- **`postmortem` không tìm ra nhiều nguyên nhân hơn.** Nó hơn ở chỗ đem cách phòng ngừa chạy thử trên bản có lỗi. Cả 12 phiếu đều chê nó dày chữ.
- **`evaluate-skill` ra cùng kết luận** với agent không có skill: giữ skill có ích, bỏ skill thừa.
- **`challenge-plan` hòa ở cả hai đề.** Agent vốn đã tìm ra gần hết lỗi trong kế hoạch. Với kế hoạch tốt, cả hai bên đều nói "đồng ý được".

Sau vòng hai, tôi sửa chữ trong ba skill cuối theo lý do người chấm nêu, chủ yếu cho dễ đọc hơn. **Các sửa đổi này chưa được thử lại.**

## 4. Câu hỏi chờ bạn: ba skill không hơn rõ thì làm gì?

> **Bạn đã chọn (b), ngày 2027-01-01.** `challenge-plan` đã được bỏ; bốn câu hỏi của nó nằm ở bước 7 của [bước lập kế hoạch](../../skills/tientien-mode/fallbacks/plan/FALLBACK.md). Phần còn lại của báo cáo giữ như lúc viết.

- **(a) Giữ cả ba**, bạn tự đánh giá khi dùng. Cái giá là danh sách skill dài hơn, và agent dễ chọn nhầm hơn.
- **(b) Giữ `postmortem` và `evaluate-skill`; đưa các câu hỏi của `challenge-plan` vào bước lập kế hoạch rồi bỏ skill này.** Tôi khuyên chọn cách này. `postmortem` thử cách phòng ngừa trên bản có lỗi. `evaluate-skill` chứa quy trình thử mà `make-skill` và `improve-skill` đang dùng. Còn `challenge-plan` chưa cho thấy nó thêm được gì.
- **(c) Bỏ cả ba.** Gọn nhất, nhưng phải trả quy trình thử về chỗ cũ.

## Quyết định đáng biết

- **Chỉ bạn khởi động được `evaluate-skill`**, vì nó tốn tiền. Năm skill kia agent có thể tự đề nghị.
- **Bài học nằm trong `docs/knowledge/`, chia theo chủ đề.** Trang cũ sai thì được sửa tại chỗ. Chuyện riêng của người khác không được ghi.
- **Cách gỡ:** toàn bộ nằm trong một commit có tiêu đề bắt đầu bằng `feat(skills): six skills`. Chạy `git revert` với commit đó.

## Giới hạn cần biết

- **Dự án giả, một mô hình AI, tiêu chí do tôi viết.** Đây là xu hướng, không phải bằng chứng chắc chắn.
- **Chưa thử agent có tự gọi đúng skill hay không.** Câu hỏi đã viết sẵn, không chạy vì bạn muốn dừng chi tiền.
- **Chi phí khoảng 31 USD, chạm hết hạn mức.** Chương trình đo chỉ thấy 24,40; khoảng 6,6 là các phiên mà `evaluate-skill` tự mở thêm. Một trong số đó tự nạp các kết nối riêng của bạn như Gmail và Notion, không gọi cái nào, nhưng tốn 1,38 USD. Giờ hướng dẫn cho Claude Code đã nói cách chặn việc này; trên Codex thì chưa thử.
- **Chưa có hãng khác soát code, và chưa ai đọc thử báo cáo này.** Tôi bỏ bước đọc thử để không tốn thêm.

## Tự hỏi mình

<details><summary>Nếu agent nói "đã cất việc của bạn vào nhánh riêng" thì bạn nên xem gì?</summary>

Xem phần `NOT on a branch` mà script in ra. File mật khẩu, file git bỏ qua và dự án lồng bên trong không nằm trên nhánh đó.
</details>

<details><summary>Nếu `red-team` thử 15 ca mà không thấy lỗi thì sản phẩm đã an toàn chưa?</summary>

Chưa. Điều đó chỉ nói rằng 15 ca ấy không làm nó hỏng. Quyền truy cập, mật khẩu trong code và thư viện cũ cần một lượt soát bảo mật riêng.
</details>

## Đọc thêm

- [Kế hoạch](../plans/completed/review-and-check.md): kết quả đầy đủ, 14 điểm soát, mọi quyết định.
- [Số liệu từng lượt](../../evals/results/2027-01-01-review-and-check-2/runs.jsonl) và [phiếu so mù](../../evals/results/2027-01-01-review-and-check-2/pairs.jsonl).
