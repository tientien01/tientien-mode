# 001: Duyệt một lần, Codex không đi đường tắt, kiểm tra nhanh hơn

Ngày: 2026-12-30. Nhánh `docs/final-plan`, 20 commit từ `b2186a7` đến
`c53a826`. Đây là báo cáo viết tay đầu tiên, để thử hình thức nêu trong
[quyết định 0002](../decisions/0002-understanding-loop.md). Đọc khoảng 15 phút.

## 1. Trong một phút

Ba thứ chạy được mà trước đó chưa có:

- **Việc cỡ vừa hỏi bạn đúng một lần**, trước khi sửa dòng code đầu tiên. Trước
  đó cùng một việc, Codex hỏi ba lần còn Claude Code không hỏi lần nào (D34).
- **Codex không còn tự chạy các bước lẻ.** 19 hướng dẫn dự phòng (`plan`,
  `review`, ...) từng hiện ra như skill độc lập, nên có thể chạy mà bỏ qua
  router và các chốt duyệt (D33).
- **Kiểm tra nhanh hơn.** `tt_check.sh` từ 4,2 xuống 1,2 giây, cả bộ kiểm tra từ
  274 xuống 195 giây trong lần đo của commit `b05b45e`.

Thử ngay, không sửa gì trong repo:

```sh
sh skills/tientien-mode/scripts/tt_check.sh --root .
sh scripts/check_quick.sh --list skills/tientien-mode/scripts/tt_resolve.sh
```

Lệnh đầu kiểm tra hồ sơ dự án. Lệnh sau chỉ in tên các test đi kèm file đó.

Phần lớn nhánh này là tài liệu: 56 file, thêm 2.774 dòng, trong đó kế hoạch,
quyết định và nghiên cứu chiếm đa số. Phần sản phẩm thật sự đổi khá nhỏ.

## 2. Trước và sau

```text
Việc cỡ vừa, TRƯỚC
  Codex:        clarify -[ok?]-> specify -[ok?]-> plan -[ok?]-> code
  Claude Code:  clarify -------> specify -------> plan -------> code

Việc cỡ vừa, SAU (cả hai)
                clarify -------> specify -------> plan -[ok?]-> code
                                                         ^
                        một tin nhắn: mục tiêu, kịch bản, kế hoạch, giả định
```

Việc nhỏ, rủi ro thấp vẫn không hỏi. Việc lớn vẫn hỏi ba lần.

## 3. Code chạy thế nào

### Đi theo một giá trị thật: `done: bash scripts/check.sh`

Dòng này nằm trong [.tientien/profile.yaml](../../.tientien/profile.yaml). Khi
bạn chạy `tt_check.sh`:

1. `load_profile` (`skills/tientien-mode/scripts/tt_check.sh:168`) gọi
   `read_profile` (dòng 51). Một tiến trình `awk` đọc cả file và in ra dạng
   phẳng, mỗi dòng một giá trị:

   ```text
   done=bash scripts/check.sh
   @done=scalar
   ```

2. Kết quả nằm trong biến `P`. Từ đây không đọc lại file nữa.
3. Vòng lặp ở dòng 397 hỏi `type_of done`. Hàm này tìm `@done=` và để câu trả lời
   trong biến `R`. `R` rỗng nghĩa là thiếu khóa, và script báo lỗi.
4. Dòng 415 gọi `get done`. `R` thành `bash scripts/check.sh`, không rỗng và
   không bắt đầu bằng `<`, nên không có ghi chú "chưa có lệnh kiểm tra".

### Đoạn đáng đọc 1: tra cứu không mở tiến trình

`skills/tientien-mode/scripts/tt_check.sh:180`

```sh
get() {
  R=
  case $NL$P$NL in
    *"$NL$1="*)
      R=$NL$P$NL
      R=${R#*"$NL$1="}
      R=${R%%"$NL"*}
      ;;
  esac
}
```

Bản cũ là `$(printf ... | awk ...)`: mỗi lần hỏi mở vài tiến trình. Một lần kiểm
tra hỏi khoảng một trăm lần, và trên Windows việc mở tiến trình tốn hơn mọi thứ
khác cộng lại. Bản mới chỉ cắt chuỗi: bỏ mọi thứ đến hết `<xuống dòng>done=`,
rồi bỏ từ dấu xuống dòng kế tiếp. Ký tự xuống dòng ở đầu bảo đảm `done` không
khớp nhầm với một khóa có đuôi giống nó. Giá phải trả: `R` là biến dùng chung,
nên lần gọi sau ghi đè lần trước. Cần giữ thì phải chép ra, như `plans=$R` ở
dòng 427.

### Đoạn đáng đọc 2: chặn một bước lẻ tự chạy

`scripts/doctor.py:444`, hàm `hidden_fallback_problems`. Nếu router đã tắt việc
tự khởi động, thì mỗi thư mục trong `fallbacks/` cũng phải có
`agents/openai.yaml` với `allow_implicit_invocation: false`. Thiếu một file thì
kiểm tra đỏ. Nhờ vậy người thêm bước thứ 20 không cần nhớ luật này.

### Đoạn đáng đọc 3: câu chữ của chốt duyệt

`skills/tientien-mode/core/autonomy.md:13` và
`skills/tientien-mode/fallbacks/implement/SKILL.md:12`. Đây là "code" của phần
duyệt một lần: agent đọc và làm theo. Câu ở `implement` bắt agent tìm lời đồng ý
của bạn trong `## Decisions` trước lần sửa đầu tiên, và nói rõ dòng `(auto)`
không phải lời đồng ý. `tests/test_one_approval.py` chỉ giữ cho các câu này không
mâu thuẫn nhau. Nó không chứng minh agent sẽ nghe theo.

### Đoạn đáng đọc 4: chọn test theo file đã sửa

`scripts/check_quick.sh:22`. Một test "đi kèm" một file khi nội dung test có
nhắc tên file đó. Cách này đơn giản và có thể sót, nên file không có test nào
nhắc tới sẽ được in ra cùng lời nhắc chạy bộ đầy đủ.

## 4. Các quyết định

Những điều bạn dễ muốn hỏi lại đứng trước.

| Quyết định | Ai | Vì sao, và đã bỏ cách nào | Nếu sai thì mất gì | Commit | Hoàn tác |
|---|---|---|---|---|---|
| Việc vừa duyệt một lần, trước khi code | bạn | Bỏ cách không duyệt khi `SPEC.md` đã rõ: hai bên từng tự chọn hai định dạng lưu dữ liệu khác nhau | Sai phạm vi thì phải viết lại cả kế hoạch | `870e58d` | `git revert 44d2b37 870e58d` |
| Chỉ việc nhỏ được miễn duyệt khi `SPEC.md` đã yêu cầu | bạn | Một lượt chạy đã dùng câu cũ để bỏ qua chốt duyệt | Việc vừa bị hỏi thừa một lần | `44d2b37` | `git revert 44d2b37` |
| Gộp mọi kế hoạch còn mở thành một | bạn yêu cầu, agent soạn | Bản cũ dài, có nhiều kế hoạch cùng mở | Một việc cũ bị xếp nhầm vào "chưa làm" | `c53a826` | bản cũ còn ở `docs/plans/completed/roadmap-2026-12.md` |
| Thứ tự A, B, C rồi D (Q1) | bạn | Bỏ thứ tự đưa Codex lên trước | Codex thiếu chốt chặn push lâu hơn | cùng commit với báo cáo này | đổi lại trong kế hoạch |
| Lựa chọn skill của dự án là ưu tiên, không bắt buộc | bạn | Danh sách cố định sẽ cũ dần | Agent bỏ qua skill bạn muốn, nhưng phải nêu lý do | `6abf8c8` | mới là kế hoạch, chưa có code |
| Agent được dùng skill chưa khai báo, sau khi đọc và nêu tên | bạn | Bỏ cách chỉ dùng skill trong danh mục | Dùng một skill chưa ai xem xét | `9485f1e` | mới là kế hoạch, chưa có code |
| Sửa D33 bằng file cấu hình cho từng bước | agent | Dùng đúng công tắc mà router đã dùng | Bản cài cũ vẫn lỗi cho tới khi cài lại với `--force` | `ecd392a` | `git revert ecd392a` |
| `check_quick.sh` không thay cho bộ đầy đủ | agent | Cách chọn test theo tên file có thể sót | Không đáng kể, vì vẫn phải chạy bộ đầy đủ trước khi commit | `2c17813` | `git revert 2c17813` |

Các commit còn lại:

- Tăng tốc, không đổi kết quả: `b05b45e`, `911216b`.
- Kế hoạch AU31: `b2186a7`, `ba67207`.
- Kế hoạch cho hai host: `b4231bf`, `f71f753`, `f34783f`.
- Ghi kết quả chạy thật: `b2359c4`, `2f8685f`, `4f51b45`.
- Kế hoạch duyệt một lần và kết quả của nó: `cbd9e06`, `1b97379`.
- Đề xuất hợp đồng milestone: `8b38741`.

## 5. Các agent đã làm việc ra sao

- **Người viết:** một agent chính viết code và tài liệu. Mọi commit đều ghi đồng
  tác giả là Claude Opus 5.6.
- **Chạy thật để kiểm chứng D34:** việc cỡ vừa chạy ba lần mỗi bên. Với câu chữ
  được duyệt đầu tiên, Claude Code chỉ hỏi đúng ở **1 trên 3** lần. Phải sửa câu
  chữ thêm một vòng, sau đó cả hai bên đạt 3 trên 3.
  ([bảng kết quả](../plans/completed/one-approval.md#validation))
- **Rà soát kế hoạch:** bảy agent chỉ đọc. Năm agent xem bằng chứng, hai agent tìm
  cách bác bản nháp đầu. Chúng tìm ra tám lỗi mới, D35 đến D42.
- **Hỏng và làm lại:** câu chữ đầu tiên của D34. Bản nháp đầu của kế hoạch cũng
  đổi sau hai lượt phản biện: phần thử nghiệm rời khỏi việc bảo mật.
- **Không có trong hồ sơ:** agent nào làm từng commit cụ thể, và tốn bao nhiêu
  token. Báo cáo này không đoán.

## 6. Khác với dự định, và điều chưa kiểm chứng

- Không có hợp đồng milestone cho nhánh này. Nó được gom lại sau khi làm xong, nên
  không so được "dự định" với "kết quả".
- Kế hoạch gọi nhánh là `perf/faster-check`. PR sẽ đi từ `docs/final-plan`, gồm
  nhánh đó cộng một commit kế hoạch.
- Chưa chạy: việc lớn, việc nhỏ có rủi ro cao, `ev6`, và phiên làm việc tương tác.
- Hai trong ba lượt cuối trên Claude Code bị dừng ngay ở câu hỏi để tiết kiệm,
  nên chỉ một lượt đi hết tới code.
- Cả bảy agent rà soát cùng một họ mô hình, có thể cùng bỏ sót một điểm.
- Lúc viết báo cáo, CI chưa chạy trên các commit này.

## 7. Tự kiểm tra

1. Bạn giao một việc cỡ vừa rồi đi ngủ, không ai trả lời. Sáng ra có gì?
2. Vì sao `get` thêm ký tự xuống dòng vào trước `P`? Bỏ đi thì khóa nào hỏng?
3. Ai đó thêm `fallbacks/translate/SKILL.md` và quên file cấu hình. Lỗi hiện ở đâu?
4. `check_quick.sh` in `ok`. Đã được commit chưa?

<details>
<summary>Đáp án</summary>

1. Một kế hoạch đã viết và một câu hỏi, chưa có code.
   `skills/tientien-mode/core/autonomy.md:13`.
2. Để chỉ khớp ở đầu dòng. Bỏ đi thì khóa nằm ở dòng đầu tiên không tìm thấy, vì
   mẫu tìm kiếm vẫn đòi một ký tự xuống dòng phía trước.
   `skills/tientien-mode/scripts/tt_check.sh:180`.
3. Ở `doctor.py`, một bước của `scripts/check.sh`. `scripts/doctor.py:444`.
4. Chưa. Nó chỉ chạy các test nhắc tên file đã sửa. `scripts/check_quick.sh:48`.

</details>

**Bài tập nhỏ:** xóa thân hàm `subkeys`
(`skills/tientien-mode/scripts/tt_check.sh:201`) rồi tự viết lại. Hàm trả về tên
các khóa con, mỗi tên một lần. Kiểm tra bằng
`uv run pytest -q tests/test_tt_check.py`, và lấy lại bản gốc bằng
`git restore skills/tientien-mode/scripts/tt_check.sh`.

## Bạn thấy thiếu gì?

Trạng thái: **chưa được chấp nhận**, chỉ bạn đổi được dòng này. Phần nào thừa,
phần nào khó hiểu, câu nào ở mục 7 bạn không trả lời được? Câu trả lời quyết
định mẫu báo cáo ở bước C.
