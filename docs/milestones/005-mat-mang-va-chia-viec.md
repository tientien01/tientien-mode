# 005: Mất mạng chỉ tốn vài phút, và việc nhỏ thì không nên chia

Ngày: 2026-12-31. Từ `226df4b`, trên nhánh `docs/steady-and-fast`, chưa push. Đây là hai plan
của [đợt này](../plans/active/steady-and-fast.md), tiếp theo
[báo cáo 004](004-host-kia-viet-code-va-doi-host.md). Đọc khoảng 10 phút.

## 1. Trong một phút

- **Mất mạng khi Codex hoặc Claude đang làm việc được giao:** `tt_run.sh` dừng sau 5 đến 6
  phút, ghi "connection lost" và giữ file dở dang. Năm phút sau có thể gọi lại host đó.
  Trước đây nó chờ 30 phút rồi nghỉ thêm một giờ.
- **Phiên đang dẫn bị tắt ngang:** host kia đọc plan và làm tiếp, đủ 10/10 điều bạn dặn
  cùng lý do, cả hai chiều.
- **"Làm nhanh lên":** với việc một agent làm xong trong một hai phút, chia cho ba agent phụ
  không nhanh hơn đáng kể và tốn gấp 2 đến 3 lần. Agent sẽ tự làm và nói lý do.
- **Chưa biết:** việc dài cả giờ có nên chia không. Đợt này không đo.
- Bản 0.8.0 đang cài trên máy chưa có những thay đổi này.

Thử phần nhận ra mất mạng, không gửi gì ra ngoài:

```sh
uv run pytest -q tests/test_tt_run.py -k "lost or healthy or gone or itself"
```

## 2. Trước và sau

```text
Mất mạng giữa chừng
  TRƯỚC  chờ hết 30 phút -> "unavailable" -> không gọi host đó trong 1 giờ
  SAU    host tự ghi "mất kết nối" vào log -> launcher thấy, dừng, so file
         -> mã 4, giữ file dở -> 5 phút sau gọi lại được

Phiên bị tắt ngang
  TRƯỚC  plan có quyết định, đôi khi thiếu lý do
  SAU    lời bạn dặn và lý do vào plan trước khi agent ghi file đầu tiên
```

## 3. Code chạy thế nào

Các dòng dưới đây ở `skills/tientien-mode/scripts/tt_run.sh`.

1. `watch_worker` (400) chạy cạnh agent, 5 giây xem log một lần.
2. `connection` (374) đọc các dòng mới và trả về một chữ: `lost`, `mixed`, `other`.
3. Codex phải báo lại sau ít nhất 15 giây mà không có gì xen giữa. Claude chỉ báo một lần, nên
   launcher chờ thêm 2 phút không có gì mới.
4. Trước khi dừng, dòng 427 xem agent còn chạy không và log có vừa dài thêm không.
5. Guard so file như mọi lần. Agent chạm file ngoài phạm vi thì vẫn là mã 1.
6. Dòng 274 chọn thời gian nghỉ: 5 phút nếu mất mạng, một giờ với lý do khác.

**Vì sao không dùng "im lặng quá lâu":** một bộ test chạy 8 phút cũng im lặng. Launcher chỉ
tin lời của chính Codex hoặc Claude trong log.

**Vì sao Codex phải báo hai lần:** agent có thể đang đọc một file chứa đúng dòng báo lỗi đó. Dòng
trích chỉ hiện một lần. Mạng nối lại được thì các dòng báo dồn trong vài giây rồi thôi.

**Vì sao không dùng log JSON của Codex:** log đó không ghi model nào trả lời, mà biên nhận bắt
buộc phải có (R19).

## 4. Các quyết định

| Quyết định | Ai | Vì sao, và đã bỏ cách nào | Nếu sai thì mất gì | Commit | Hoàn tác |
|---|---|---|---|---|---|
| Làm cả A và B, có giới hạn số phiên | bạn | A sửa lỗi đã gặp, B trả lời câu hỏi về nhiều agent | Phần lớn tiền nằm ở B | `b3fab49` | - |
| Việc nhỏ thì một agent, kể cả khi cần nhanh | agent, theo bảng bạn đã duyệt | Không cặp nào nhanh hơn 30 % | Việc lớn có thể bị làm chậm hơn cần thiết | commit chứa báo cáo này | sửa mục "Make it fast" trong `references/agents.md` |
| Nhận ra mất mạng từ log, không từ im lặng | agent | Bỏ cách hạ giới hạn thời gian, vì nó dừng cả test dài | Host đổi câu chữ thì lại chờ 30 phút như cũ | `ec882e3` | `git revert ec882e3` |
| Claude trả kết quả dạng luồng | agent | Dạng cũ không in gì cho tới khi xong | - | `ec882e3` | như trên |
| Ghi lý do trước lần ghi đầu | agent, có trong plan | Lần trước mất 2 lý do trong 10 | Plan dài thêm vài dòng | `ec882e3` | như trên |
| Không sửa lỗi D56 của guard | agent | File đó ngoài danh sách bạn duyệt | Xem mục 6 | `ec882e3` | - |

Không có thay đổi nào khó hoàn tác. Commit còn lại: `d724224` chốt đề đo trước khi chạy.

## 5. Các agent đã làm việc ra sao

- **Codex phản biện plan:** 12 điểm, 11 điểm đúng, một điểm đúng một nửa.
- **Codex review plan A:** 10 điểm, đều đã xử lý. Nặng nhất: câu trả lời bị cắt cụt vẫn có thể được
  tính, và `--timeout 08` làm mất luôn giới hạn thời gian.
- **Review phép đo B:** một agent dùng model Claude khác, 10 điểm. Các con số trong bảng đều đúng; sai ở phần
  diễn giải, nặng nhất là thời gian merge ghi 20 đến 50 giây trong khi thật ra là 15 đến 23 giây.
  Đã sửa phần chữ, không đổi đề đo.
- **Hỏng và làm lại, đều do khung thử của agent chính:** sửa launcher khi ba phiên còn đang
  chạy nó, đã trả lại kịp; đặt repo thử trong thư mục khóa quyền; đặt repo thử trong thư mục plugin.
  Vì vậy hai suất phiên dự phòng đã dùng hết.
- **Số phiên:** Codex 13/14, Claude 14/14. Các phiên Claude ghi lại được giá cộng lại khoảng
  7,2 USD; hai phiên bị dừng giữa chừng không có giá.

| Thử thật, repo giả lập, mỗi loại một lần | Kết quả |
|---|---|
| Codex mất mạng, hai lần | Dừng sau 358 và 354 giây, giữ file |
| Claude mất mạng | Dừng sau 310 giây, giữ file |
| Codex chạy một kiểm tra im lặng 485 giây | Không bị dừng |
| Claude bị tắt ngang, Codex làm tiếp | 10/10, làm xong, 15 test xanh |
| Codex bị tắt ngang, Claude làm tiếp | 10/10, làm xong, 12 test xanh |

| Đo chia việc | Một agent | Agent chính và ba agent phụ | Chi phí |
|---|---|---|---|
| Sáu sửa chữa riêng, Claude | 94 và 100 giây | 96 và 93 giây | 2,6 và 2,1 lần |
| Một thay đổi qua sáu file, Claude | 71 và 76 giây | 122 và 128 giây | 3,1 và 1,9 lần |
| Sáu sửa chữa riêng, Codex | 127 giây | 118 giây | 5,1 lần token vào, phần lớn từ cache |

## 6. Khác với dự định, và điều chưa kiểm chứng

- **Codex hết hạn mức giữa lượt đo thứ hai.** Phía Codex chỉ có một cặp số liệu, và phần B
  được review bằng một model Claude khác thay cho Codex.
- **Phép đo không nói gì về chất lượng.** Mọi phiên chạy xong đều đạt hết test ẩn, nên đề quá dễ
  để thấy khác biệt.
- **Xét chặt thì các cặp Claude không kết luận được gì**, vì log không ghi mức effort. "Một
  agent" là mặc định được giữ lại, không phải điều đã chứng minh.
- Sáu phiên chạy cùng lúc trong mỗi lượt, không xen kẽ như plan ghi.
- **Ngưỡng 15 giây của Codex chưa chạy với mạng thật.** Hai lần thử thật dùng ngưỡng cao hơn;
  ngưỡng này mới được phát lại theo mốc giờ đã ghi, ước tính dừng ở khoảng 340 giây.
- **Claude mất mạng kết thúc bằng mã 1** do lỗi khung thử. Mã 4 mới có test giả lập.
- **Chiều Codex sang Claude:** trạng thái lúc bị tắt được dựng lại từ log của Codex.
- **Lỗi mới D56, chưa sửa:** guard báo "ok, 0 files" khi git không đọc được file agent viết.
  Launcher chặn được ở bước sau nếu agent báo đã xong.
- Các sửa đổi sau review chưa ai review lại. Chưa có CI, nên macOS và Linux chưa chạy.

## 7. Tự kiểm tra

1. Codex đang chạy bộ test 8 phút thì mạng vẫn tốt. Launcher có dừng nó không?
2. Agent đọc một file có dòng `ERROR: Reconnecting... 2/5` rồi nghĩ 40 giây. Có bị dừng không?
3. Mất mạng sau khi agent đã sửa một file ngoài phạm vi. Mã thoát là gì, worktree dùng lại được không?
4. Bản Codex sau đổi câu "Reconnecting". Chuyện gì xảy ra?

<details>
<summary>Đáp án</summary>

1. Không. Im lặng không được tính. `tt_run.sh:400`.
2. Không. Dòng đó chỉ hiện một lần, kèm nội dung khác. `tt_run.sh:374`.
3. Mã 1, và phải dùng worktree mới, vì guard chạy trước khi xét lý do dừng.
4. Quay về như cũ: chờ hết `--timeout`. Không có gì bị báo sai.

</details>

**Bài tập nhỏ:** xóa thân hàm `connection` rồi viết lại, kiểm tra bằng lệnh ở mục 1. Lấy lại bản
gốc bằng `git restore skills/tientien-mode/scripts/tt_run.sh`.

## 8. Bạn thấy thiếu gì?

Trạng thái: **chưa được chấp nhận**, chỉ bạn đổi được dòng này.
