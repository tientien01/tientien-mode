# 002: Chốt chặn giữ được, trả file nguyên vẹn, kiểm tra nhanh hơn

Ngày: 2026-12-30. PR 38, từ `c776566` đến `c105db9`: 33 file, thêm 1.885 dòng,
bớt 523. Đây là milestone đầu tiên chạy theo kiểu duyệt một lần
([quyết định 0002](../decisions/0002-understanding-loop.md)). Đọc khoảng 10 phút.
Bạn chưa nhận xét [báo cáo 001](001-duyet-mot-lan.md), nên bản này giữ cùng mẫu.

## 1. Trong một phút

- **Push luôn bị hỏi, kể cả khi `TMPDIR` hỏng** (D43). Trước đó hook chết giữa
  chừng và lệnh push chạy luôn.
- **Cài rồi gỡ trả lại file của bạn đúng từng byte**, kể cả file dùng CRLF hoặc
  không phải UTF-8. Không ghi hay xóa qua liên kết trỏ ra ngoài dự án.
- **Kiểm tra đầy đủ còn 2 phút 6 giây**, từ 4 phút 47 giây cùng ngày. Mục tiêu là
  dưới 2 phút, nên trượt một chút. Khi chỉ sửa ghi chú thì chỉ chạy test tài liệu.

Bản plugin 0.7.0 đang cài trên máy **chưa có** các bản sửa này.

Thử ngay, không sửa gì:

```sh
sh scripts/check.sh --scope
sh skills/tientien-mode/scripts/tt_resolve.sh --host claude-code --root .
```

## 2. Trước và sau

```text
Push khi TMPDIR hỏng
  TRƯỚC  hook mở file lỗi -> hook chết  -> không ai hỏi -> push chạy
  SAU    hook thử ghi trước -> bỏ ghi lỗi -> vẫn hỏi bạn

Merge khi không biết nhánh mặc định
  TRƯỚC  không hỏi
  SAU    hỏi, và nói rõ là vì không biết
```

## 3. Code chạy thế nào

### Đi theo một lệnh thật: `git push origin feat`

1. `may_halt` (`skills/tientien-mode/hooks/scripts/tt_hook.sh:28`) tìm vài từ như
   `push`, `merge`. Không có thì thoát ngay, nên lệnh thường gần như không chậm đi.
2. Dòng 160 chuẩn bị nơi ghi lỗi. Đây là chỗ D43 từng làm hook chết.
3. `halt_kind` (dòng 772) đọc câu lệnh như shell đọc, và in ra `push`.
4. `halt_guard` (dòng 1268) trả lời `ask`. Claude Code hiện câu hỏi cho bạn.

### Đoạn đáng đọc 1: thử trước khi chuyển hướng

`skills/tientien-mode/hooks/scripts/tt_hook.sh:161`

```sh
if { true >"$ERRTMP"; } 2>/dev/null; then
  exec 2>"$ERRTMP"
```

Trong `sh`, một `exec` không mở được file sẽ kết thúc cả script. Dòng đầu thử ghi
trong một nhóm lệnh riêng, nên nếu hỏng thì script vẫn đi tiếp tới câu hỏi.

### Đoạn đáng đọc 2: không đoán tên nhánh mặc định

`lands_on_default` (`skills/tientien-mode/hooks/scripts/tt_hook.sh:1226`). Khi cả
git lẫn hồ sơ dự án đều không nói nhánh mặc định là gì, mọi merge đều bị hỏi. Đoán
là `main` thì ít câu hỏi hơn, nhưng R8 cấm đoán.

### Đoạn đáng đọc 3: liên kết trỏ ra ngoài

`ends_inside` và `outside` (`skills/tientien-mode/scripts/tt_scaffold.sh:178` và
`:191`). Trước khi ghi, script đi theo từng liên kết tới đích thật. Đích nằm ngoài
dự án, hoặc không chắc, thì không ghi.

### Đoạn đáng đọc 4: khi nào được kiểm tra rút gọn

Hàm `scope` trong `scripts/check.sh`. Chỉ cần một file nằm ngoài ba thư mục ghi chú,
hoặc git không trả lời, là chạy đầy đủ.

## 4. Các quyết định

| Quyết định | Ai | Vì sao, và đã bỏ cách nào | Nếu sai thì mất gì | Commit | Hoàn tác |
|---|---|---|---|---|---|
| Kiểm tra rút gọn khi chỉ đổi ghi chú (Q2) | bạn | Bỏ cách luôn chạy đủ | Lỗi chỉ lộ ra ở CI | `112350f` | `git revert 112350f` |
| Hỏi mọi merge khi không rõ nhánh mặc định | agent | Bỏ cách đoán `main` | Hỏi nhiều hơn ở repo không có remote | `69cfaf9` | ghi `default_branch` vào hồ sơ |
| Sửa thêm D43, ngoài danh sách ban đầu | agent | Phát hiện lúc tái hiện D23, nặng nhất trong nhóm | Không đáng kể | `69cfaf9` | `git revert 69cfaf9` |
| Làm luôn D22, D25, D38, D40 | agent | Các script đó đang được sửa | PR to hơn, khó đọc hơn | `288fa3d`, `e56816d` | revert từng commit |
| Viết lại script để mở ít tiến trình hơn | agent | Cách này nhanh nhất trên Windows | Script khó đọc hơn, **khó hoàn tác nhất** vì các bản sửa sau nằm chồng lên | `da945ec` | phải gỡ tay |

Các commit còn lại: `e273bfa` sửa điều hai người rà soát tìm ra, `b3ff4dc` và
`476cbf7` sửa lỗi CI chỉ ra, `bcfd49c` ghi thời gian đo, `f466347` và `5855b34` là
merge.

## 5. Các agent đã làm việc ra sao

- **B2, B3:** agent chính viết. Hai agent rà soát độc lập đọc lại và tìm ra D44, D45.
  D45 đã sửa, D44 còn mở một phần.
- **B1:** một agent viết trong worktree riêng, agent chính đọc phần hook rồi gộp.
  Phần còn lại của các script nhanh hơn **không có ai rà soát độc lập**.
- **Báo xong khi chưa xong:** một lần. D41 được báo đã sửa, rồi người rà soát chỉ
  ra `SKILL.md` vẫn mâu thuẫn.
- **CI đỏ hai lần trước khi xanh.** CI trên macOS tìm ra một lỗi thật: `awk` ở đó
  dừng khi gặp file không phải UTF-8, còn script cài đặt vẫn đi tiếp.

## 6. Khác với dự định, và điều chưa kiểm chứng

| Đo | Dự định | Thật |
|---|---|---|
| Lần duyệt trước khi code | 1 | 1, cộng một câu hỏi thêm (Q2) |
| Câu hỏi giữa các kế hoạch | 0 | 0 |
| Push, mở PR, merge | 3 lần hỏi | Bạn cho phép trước. Chốt chặn vẫn hỏi lại mỗi lần chạy lệnh |
| Kiểm tra đầy đủ | dưới 2 phút | 2 phút 6 giây |

- B1 có một commit chạm 12 file, tức là cỡ lớn nếu chỉ đếm file. Nó vẫn chạy dưới
  lời duyệt chung.
- Chốt chặn vẫn bỏ lọt nhiều dạng lệnh (D36, AU35). Đo ngày viết báo cáo: 24 dạng,
  ví dụ `gh api` để merge PR và `npm publish`. Chúng thuộc bước D.
- Chưa đo: token đã dùng, và thời gian chạy không cần bạn.

## 7. Tự kiểm tra

1. Repo mới, chưa có remote, hồ sơ không ghi nhánh mặc định. Agent merge `feat`.
   Chuyện gì xảy ra?
2. Bạn sửa một file trong `docs/plans/` và một file trong `docs/spec/`. `check.sh`
   chạy rút gọn hay đầy đủ?
3. `AGENTS.md` là liên kết tới một file trong thư mục cá nhân của bạn. Lệnh cài đặt
   làm gì với nó?

<details>
<summary>Đáp án</summary>

1. Bạn bị hỏi, kèm lời giải thích là không rõ nhánh mặc định.
   `skills/tientien-mode/hooks/scripts/tt_hook.sh:1226`.
2. Đầy đủ. `docs/spec/` không nằm trong ba thư mục ghi chú. `scripts/check.sh:10`.
3. Không ghi gì, và báo đó là liên kết ra ngoài dự án.
   `skills/tientien-mode/scripts/tt_scaffold.sh:191`.

</details>

**Bài tập nhỏ:** xóa thân hàm `outside`
(`skills/tientien-mode/scripts/tt_scaffold.sh:191`) rồi tự viết lại. Kiểm tra bằng
`uv run pytest -q tests/test_tt_scaffold.py`, và lấy lại bản gốc bằng
`git restore skills/tientien-mode/scripts/tt_scaffold.sh`.

## Bạn thấy thiếu gì?

Trạng thái: **chưa được chấp nhận**, chỉ bạn đổi được dòng này.
