# 003: Claude và Codex góp ý cho nhau, và một mình host nào cũng chạy đủ

Ngày: 2026-12-31. Từ `b6bb01b` đến `85188a5`: 30 file, thêm 1.805 dòng, bớt 142.
Đây là đợt 0 và đợt 1 của [plan hai host](../plans/completed/two-hosts.md), trên nhánh
`feat/two-hosts`, chưa push. Đọc khoảng 12 phút.

## 1. Trong một phút

- **Nhờ được host kia góp ý, cả hai chiều.** Claude dẫn thì Codex soi, và ngược lại.
  Host kia đọc một bản sao, không sửa được code của bạn.
- **Chỉ có một host vẫn chạy đủ.** Host kia hết quota, chưa đăng nhập hay chưa cài thì
  có một dòng thông báo, rồi host đang dùng tự làm phần đó.
- **Chữ "ok" đáng tin hơn.** Trước đây một review trống rỗng vẫn được báo `ok`.
- **Chưa có:** host kia viết code (đợt 2), đổi host giữa chừng (đợt 3). Bản 0.8.0 đang
  cài trên máy chưa có những thay đổi này.

Thử ngay, không gửi gì ra ngoài (chỉ in ra lệnh sẽ chạy):

```sh
echo "Goal: thu" >/tmp/the.md
sh skills/tientien-mode/scripts/tt_run.sh reviewer /tmp/the.md --user-asked --dry-run
```

## 2. Trước và sau

```text
Nhờ host kia review
  TRƯỚC  thẻ việc -> Codex đọc thẳng thư mục của bạn -> thoát mã 0 là "ok"
  SAU    thẻ việc -> bản sao sạch -> Codex hoặc Claude -> có câu trả lời dùng được?
                                                            có    -> ok + biên nhận
                                                            không -> host tự làm tiếp

Host kia hết quota
  TRƯỚC  lỗi, và agent phải tự hiểu nên làm gì
  SAU    mã 4, một dòng nói rõ, nghỉ một giờ rồi mới thử lại
```

## 3. Code chạy thế nào

### Đi theo một lệnh thật: `tt_run.sh reviewer the.md`

Mọi dòng dưới đây ở `skills/tientien-mode/scripts/tt_run.sh`.

1. Kiểm quyền trước khi làm gì khác: profile có giao vai này cho bên kia không (dòng
   211), và ở chế độ `solo` thì bạn có yêu cầu không (217).
2. Nếu bên kia vừa báo hết quota trong vòng một giờ thì dừng luôn (235).
3. `tree_now` (123) chụp thay đổi hiện tại thành một cây git, không có file bị ignore,
   không có `.env*`.
4. Bản sao được dựng từ chính cây đó (337), nên thứ được đọc và thứ ghi trong biên
   nhận luôn là một.
5. Chạy Codex hoặc Claude (418), chờ tới khi xong hoặc hết giờ (430).
6. `tt_guard.sh` so lại xem agent có đụng gì ngoài phần của nó không.
7. Dòng cuối của câu trả lời phải là `findings: <số>` (465). Không có thì không tính.

### Đoạn đáng đọc 1: hết quota không phải là lỗi

`tt_run.sh:496`. Script chỉ đọc những dòng **cuối** mà chương trình nói, và bỏ phần
đứng sau dấu nháy hoặc dấu `=`. Nếu không, code đang được review mà có chữ "quota"
cũng làm Codex bị nghỉ một giờ.

### Đoạn đáng đọc 2: biên nhận

`tt_run.sh:175`. So cây git lúc review với cây git bây giờ:

```sh
if [ "$was" = "$R" ]; then R=valid; else R=stale; fi
```

Bạn commit đúng nội dung đã review thì vẫn `valid`. Sửa thêm một chữ là `stale`.

### Đoạn đáng đọc 3: agent giấu commit

`skills/tientien-mode/scripts/tt_guard.sh:210`. Agent có thể commit sửa test lên nhánh
của nó rồi đưa HEAD về chỗ cũ, và guard cũ thấy "0 file bị sửa". Giờ guard so cả đầu
nhánh. Hàm `shared` (111) còn chụp nhánh, tag, hook và config của git.

### Đoạn đáng đọc 4: Claude chỉ được đọc

`tt_run.sh:305`. Claude được gọi với đúng ba công cụ `Read,Grep,Glob`. Nó không có
shell nên script đưa sẵn diff vào đề bài.

## 4. Các quyết định

| Quyết định | Ai | Vì sao, và đã bỏ cách nào | Nếu sai thì mất gì | Commit | Hoàn tác |
|---|---|---|---|---|---|
| Cho gửi code repo này sang OpenAI và Anthropic | bạn | Không cho thì không có góp ý chéo | Code đã gửi **không thu lại được**, khó hoàn tác nhất | `14c9737` | xóa khỏi `data_consent` để ngừng gửi tiếp |
| Một host phải đủ dùng | bạn | Yêu cầu của bạn khi duyệt | - | `f5cb093` | - |
| Đọc báo cáo không phải là một bước của plan | bạn | Bạn đọc sau và báo nếu có vấn đề | - | `f5f7054` | - |
| Làm đợt này trước bước E | bạn | Bạn muốn dùng hai host sớm | Bước E chờ lâu hơn | `7a37f5e` | đổi thứ tự trong plan |
| Mặc định vẫn review bằng host đang dùng | agent, theo bảng đã duyệt | Bài dễ hai bên hòa. Host kia chỉ thêm khi rủi ro cao | Bỏ sót lỗi ở việc rủi ro vừa | `14c9737` | sửa `references/agents.md` |
| Sửa nền trước khi chạy thật | agent | Review trống mà báo `ok` thì mọi kết quả sau vô nghĩa | Chậm hơn một chút | `2696cf1` | - |
| Không duyệt một lần cho cả bốn đợt | agent | Việc động tới quyền phải hỏi riêng (R30) | Bạn bị hỏi thêm | `7a37f5e` | - |
| Bỏ giá trị `other` trong profile | agent | Danh sách hai bên đã có sẵn, và 0.8.0 không đọc được `other` | - | `2696cf1` | - |
| Host kia viết code trước, đổi host và viết song song sau | agent | Mỗi lần chỉ thêm một rủi ro mới | Đổi host đến muộn hơn | `2696cf1` | đổi thứ tự trong plan |
| Ở `solo`, script từ chối nếu thiếu `--user-asked` | agent, đã duyệt trong plan | Bỏ cách chỉ in lời nhắc | Script riêng của bạn gọi nó phải thêm cờ | `f5cb093` | `git revert` |

Các commit còn lại: `9c9bb5b` ghi bảy lỗi mới và nguồn đã đọc, `85188a5` sửa điều vòng
soi thứ hai tìm ra.

## 5. Các agent đã làm việc ra sao

- **Agent chính** viết plan, code và test.
- **Trước khi code:** một agent Claude độc lập soi bản plan đầu và khuyên không nên
  duyệt. Nó tìm ra D48 đến D53; mình tự chạy lại các lỗi nặng trước khi tin.
- **Sau đợt 0:** một Claude và một Codex cùng soi một diff. Mỗi bên 12 lỗi, trùng 5.
- **Sau đợt 1:** Codex soi lần nữa, 8 điểm, sửa 7.
- **Hỏng và làm lại:** launcher bản đầu gọi `git worktree prune`, lệnh có thể xóa đăng ký
  worktree đang nằm trên ổ tháo rời. Cả hai bên đều bắt được. Đã bỏ và có test.
- **Phiên thật:** Codex 12/18, Claude 10/10.

| So sánh | Claude phiên mới | Codex |
|---|---|---|
| Hai thay đổi nhỏ, mỗi cái 3 lỗi cài sẵn, chạy 2 lần | 12/12 | 12/12 |
| Bản sạch, 2 lần | 0 báo sai | 0 báo sai |
| Diff thật của đợt 0, 1 lần | 12, trong đó 7 chỉ Claude thấy | 12, trong đó 7 chỉ Codex thấy |

Bài nhỏ quá dễ nên không nói được ai giỏi hơn. Diff thật mới chạy một lần.

## 6. Khác với dự định, và điều chưa kiểm chứng

- Plan định chạy thật từng host với host kia "không dùng được". Mình giả lập bằng một
  lệnh không tồn tại. **Thông báo hết quota thật chưa gặp lần nào**, chỉ có chương trình
  giả nói câu tương tự.
- Claude chưa đọc diff thật của repo này qua launcher, vì đã hết trần phiên.
- Lần Codex gọi Claude do bộ duyệt tự động của Codex đồng ý, chưa phải người bấm.
- Chưa chạy trên macOS và Linux: chưa push nên chưa có CI. Test về liên kết bị bỏ qua
  trên Windows.
- Các sửa đổi trong `85188a5` có test nhưng chưa ai soi lại.
- Không sửa: lúc dừng agent, có khả năng rất nhỏ là dừng nhầm chương trình vừa nhận lại
  cùng số tiến trình (`tt_run.sh:272`).
- D44 còn mở một phần: file bị git ignore chỉ được so khi `--protect` ghi đúng tên nó.

## 7. Tự kiểm tra

1. Codex báo hết quota giữa lúc review một việc rủi ro cao. Việc có dừng không, và lần
   gọi Codex năm phút sau xảy ra chuyện gì?
2. Codex review xong, bạn sửa một dòng rồi commit. Review đó còn tính không?
3. Agent viết code sửa một file test được bảo vệ, commit lên nhánh của nó, rồi đưa HEAD
   về commit cũ. Guard nói gì?
4. Bạn chạy review khi mọi thứ đã commit và quên `--base`. Kết quả "findings: 0" có
   nghĩa là code sạch không?

<details>
<summary>Đáp án</summary>

1. Không dừng: mã 4, host đang dùng review bằng phiên mới và ghi "not cross-vendor
   checked". Năm phút sau script trả lời ngay mà không gọi Codex. `tt_run.sh:496`, `:235`.
2. Không. Biên nhận thành `stale`. `tt_run.sh:175`.
3. `protected`, mã 1, bỏ kết quả. `tt_guard.sh:210`.
4. Không. Script báo không có thay đổi nào được đọc, và biên nhận ghi
   `unchecked`. `tt_run.sh:326`.

</details>

**Bài tập nhỏ:** xóa thân hàm `family` (`tt_run.sh:263`), hàm tìm mọi tiến trình con của
một tiến trình, rồi tự viết lại. Kiểm tra bằng `uv run pytest -q tests/test_tt_run.py -k
"time_limit or stopping"`, và lấy lại bản gốc bằng `git restore
skills/tientien-mode/scripts/tt_run.sh`.

## Bạn thấy thiếu gì?

Trạng thái: **chưa được chấp nhận**, chỉ bạn đổi được dòng này.
