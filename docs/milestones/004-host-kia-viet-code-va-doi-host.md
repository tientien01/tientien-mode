# 004: Host kia viết giúp một phần code, và bạn đổi host giữa chừng được

Ngày: 2026-12-31. Từ `2f063f0` tới `a471ee3`, trên nhánh `feat/two-hosts-2`,
chưa push. Đây là đợt 2, 3 và 4 của [plan hai host](../plans/completed/two-hosts-2.md), tiếp
theo [báo cáo 003](003-hai-host-mot-minh-van-chay.md). Đọc khoảng 12 phút.

## 1. Trong một phút

- **Host kia viết được một phần code riêng, cả hai chiều.** Codex viết trong sandbox.
  Claude viết mà không có shell. Phần nào không đạt thì không được gọi là "ok".
- **Đang làm ở Claude, chuyển sang Codex làm tiếp được, và ngược lại.** Phiên mới chỉ cần
  đọc file. Nếu phiên khác vẫn đang dẫn, nó hỏi bạn một câu trước khi ghi.
- **Mở phiên từ thư mục con vẫn thấy trạng thái dự án** (lỗi D39).
- **Chưa làm, có chủ ý:** nhiều agent viết song song, agent trưởng nhóm phụ, agent nhắn tin
  cho nhau, mục lục skill. Số liệu chưa cho thấy cần.
- Bản 0.8.0 đang cài trên máy chưa có những thay đổi này.

Thử ngay, không gửi gì ra ngoài:

```sh
sh skills/tientien-mode/scripts/tt_lead.sh take --host claude-code --session thu-1
sh skills/tientien-mode/scripts/tt_lead.sh take --host codex --session thu-2      # bị từ chối
sh skills/tientien-mode/scripts/tt_lead.sh release --session thu-1
```

## 2. Trước và sau

```text
Giao một phần code cho host kia
  TRƯỚC  Codex: chạy được, nhưng "tôi bị chặn" vẫn in là ok.  Claude: không cho phép
  SAU    thẻ việc + bài kiểm tra đang đỏ -> worktree riêng -> host kia viết
         -> guard so file -> Lead đọc diff -> Lead chạy kiểm tra -> commit, merge

Đổi host
  TRƯỚC  hai phiên có thể cùng sửa, không phiên nào biết phiên kia
  SAU    phiên A trả dấu -> phiên B nhận và làm tiếp
         phiên A còn giữ dấu -> phiên B hỏi bạn
```

## 3. Code chạy thế nào

### Đi theo một lệnh thật

`tt_run.sh builder the.md --on claude --cwd ../phan --base <commit> --allow src/gia.py
--protect tests/test_gia.py`. Các dòng dưới đây ở `skills/tientien-mode/scripts/tt_run.sh`.

1. Thiếu file được sửa, commit gốc hoặc bài kiểm tra thì dừng ngay (từ dòng 203).
2. Worktree phải sạch: không có file bị ignore, liên kết ra ngoài hay repo lồng bên trong,
   và lần chạy trước không bị bỏ (từ 325).
3. `take_mark` (380) nhận chỗ. Mỗi lúc chỉ có một agent viết.
4. `not_its_files` (303) tìm thay đổi có sẵn không thuộc phần này.
5. Claude được gọi với `--restricted` (423): chỉ sửa file trong thư mục đó.
6. Guard so lại, rồi launcher xem câu trả lời (từ 588). Báo `blocked` hoặc không đổi gì là
   mã 3, không phải "ok".

### Đoạn đáng đọc 1: nhận chỗ trong một thao tác

`mkdir` hoặc thành công, hoặc báo thư mục đã có. Hai lệnh chạy cùng lúc thì chỉ một lệnh
thắng, nên không cần kiểm tra rồi mới tạo, là cách dễ bị chen ngang.

### Đoạn đáng đọc 2: nghi ngờ trước, xóa nghi ngờ sau

Dòng 530 đặt file `tt-unchecked` **trước** khi agent chạy, dòng 590 xóa nó sau khi guard
đạt. Máy tắt hay lệnh bị dừng giữa chừng thì file vẫn còn, và worktree đó không được dùng
lại. Làm ngược lại (chỉ ghi khi phát hiện lỗi) thì lần bị dừng ngang sẽ lọt.

### Đoạn đáng đọc 3: `tt_lead.sh`, do Codex viết

`--over <id>` (dòng 74) thay dấu của đúng phiên mà bạn đã đồng ý cho thay. Nếu trong lúc đó
một phiên thứ ba đã nhận dấu, lời đồng ý cũ không còn áp dụng.

### Đoạn đáng đọc 4: một giây và một byte

`tree_now` (130) sao chép index của git bằng `cp -p`. Bản cũ thiếu `-p` nên mất mốc thời
gian. Khi đó một sửa đổi cùng kích thước trong cùng một giây có thể bị git coi như chưa có.

## 4. Các quyết định

| Quyết định | Ai | Vì sao, và đã bỏ cách nào | Nếu sai thì mất gì | Commit | Hoàn tác |
|---|---|---|---|---|---|
| Làm chung đợt 2, 3, 4 trong một thỏa thuận | bạn | Bớt số lần duyệt | Pull request lớn | `9b47798` | - |
| Cho Claude viết code, không có shell | bạn, sau khi xem phép đo | Windows gốc không có sandbox cho shell của Claude | Claude không tự chạy test được | `2c7c10c` | bỏ `claude` khỏi vai `builder` |
| Cho Codex viết code trong repo này | bạn | Cần cho phần làm thật | Code gửi đi **không thu lại được**, khó hoàn tác nhất | `2c7c10c` | sửa dòng `builder` trong profile |
| Đợt 4 chỉ đếm, không xây | bạn | Chưa ai thiếu bốn món đó | Có thể muộn nếu sau này cần gấp | `a471ee3` | mở lại bằng một plan |
| Dấu phiên dẫn là file trên máy, không commit | agent, đã duyệt trong plan | Ghi vào plan thì mỗi lần mở phiên lại phải commit | Máy khác không thấy dấu | `bfc2470` | - |
| Chỉ là dấu, không phải khóa | agent, đã duyệt trong plan | Khóa do agent giữ đã hỏng ở nơi khác | Phiên không xem dấu thì không bị chặn | `bfc2470` | - |
| Giao Codex viết `tt_lead.sh` | agent | Mới, tách biệt, dễ kiểm tra, xa guard chặn push | - | `bfc2470`, `066a1a8` | `git revert` |
| Bắt buộc `--allow`, `--base`, `--protect` | agent, theo review | Thiếu một trong ba thì chữ "ok" không đáng tin | Script riêng của bạn gọi `builder` phải thêm cờ | `a471ee3` | `git revert` |

Commit còn lại: `b050e47` ghi phép đo và phần Codex phản biện plan.

## 5. Các agent đã làm việc ra sao

- **Trước khi code:** Codex phản biện plan, 13 điểm, 12 điểm đúng.
- **Codex viết `tt_lead.sh`** trong 160 giây, đạt ngay lần đầu. Phần này chờ agent chính
  91 giây, tính cả lúc đọc.
- **Review 1, một agent Claude mới:** 9 điểm. Nặng nhất: chạy lần hai trong cùng worktree thì
  thứ lần bị bỏ để lại được tính là của lần này.
- **Review 2, Codex:** 12 điểm, không điểm nào về guard chặn push. Nặng nhất: agent viết có
  thể bắt đầu khi chưa có bài kiểm tra.
- **Hỏng và làm lại:** một test của agent chính tự treo khi code chưa có tính năng. Một test
  cũ đỏ hai lần vì quên cờ mới; Codex chỉ ra lần thứ hai trước khi bộ kiểm tra chạy xong.
- **Phiên thật:** Codex 12/18, Claude 15/16, trên 3 USD cho phần Claude có ghi giá.

| Thử thật, code giả lập, mỗi loại một lần | Kết quả |
|---|---|
| Codex viết cho Claude, Claude viết cho Codex | Mỗi bên chỉ đổi đúng file của mình, kiểm tra xanh |
| Đổi host, bốn lần | Nhớ 40/40 dữ kiện. Ba lần làm xong, một lần dừng hỏi vì plan ghi câu đó đang chặn |
| Phiên khác còn giữ dấu, hai host | Nhớ 20/20, hỏi một câu, không đổi file nào |
| Host kia vắng mặt, hai host | Một dòng thông báo, rồi tự làm xong |

## 6. Khác với dự định, và điều chưa kiểm chứng

- **Số liệu đợt 4 mỏng.** Chỉ có một phần làm thật. Riêng "mục lục skill" coi như chưa đo:
  cả bốn thẻ việc đều ghi không có skill phù hợp, và chưa ai dò hết danh sách để kiểm lại.
- Lần Codex dẫn, guard chặn bước merge vì repo giả lập thiếu `default_branch`. Agent chính
  merge thay.
- Khi Codex gọi Claude, lệnh được duyệt bởi bộ duyệt tự động của Codex, không phải người.
  Launcher không phân biệt được hai trường hợp.
- Lead chạy code do agent kia viết bằng quyền của chính Lead. Quy tắc là đọc diff trước.
- Các sửa đổi sau review 2 có test nhưng chưa ai review lại.
- Chưa có CI cho nhánh này, nên macOS và Linux chưa chạy. Ba test về liên kết và tên file
  có dấu nháy bị bỏ qua trên Windows.
- Giới hạn của Claude mới đo trên 2.1.358, Windows. Đo lại bằng
  `sh evals/probe-claude-writer.sh`, khoảng 0,2 USD.

## 7. Tự kiểm tra

1. Codex đang viết thì máy mất điện. Bạn chạy lại trong cùng worktree, chuyện gì xảy ra?
2. Claude trả lời `result: done` nhưng không sửa file nào. Mã thoát là gì?
3. Bạn đồng ý cho phiên B thay phiên A. Trước khi B kịp nhận, phiên C đã nhận dấu. B có
   thay được C không?
4. Hook bị tắt, và phiên khác đang dẫn. Phiên mới có biết không?

<details>
<summary>Đáp án</summary>

1. Bị từ chối, vì `tt-unchecked` còn đó; phải dùng worktree mới. `tt_run.sh:334`, `:530`.
2. Mã 3, "changed nothing". `tt_run.sh:612`.
3. Không. `--over` ghi tên A, mà dấu đang là của C. `tt_lead.sh:74`.
4. Có, nếu nó làm theo quy tắc: `tt_lead.sh show` và `take` không cần hook. Phiên không gọi
   hai lệnh đó thì không biết. `skills/tientien-mode/core/autonomy.md`, "One session leads".

</details>

**Bài tập nhỏ:** xóa thân hàm `at_work` (`tt_run.sh:368`), hàm trả lời "còn agent nào đang
viết không", rồi tự viết lại. Kiểm tra bằng `uv run pytest -q tests/test_tt_run.py -k
"one_writer or two_writers or gone or without_a_process"`, và lấy lại bản gốc bằng `git
restore skills/tientien-mode/scripts/tt_run.sh`.

## Bạn thấy thiếu gì?

Trạng thái: **chưa được chấp nhận**, chỉ bạn đổi được dòng này.
