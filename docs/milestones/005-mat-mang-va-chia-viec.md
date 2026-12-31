# 005: Mất mạng chỉ mất vài phút, và việc nhỏ thì một agent làm là đủ

Ngày 2026-12-31 · đọc khoảng 6 phút · **chưa được bạn chấp nhận**

## Tóm tắt

Có ba thay đổi:

1. **Codex hoặc Claude mất mạng giữa chừng:** chương trình phát hiện sau 5 đến 6 phút, thay vì
   chờ hết 30 phút.
2. **Phiên làm việc bị tắt ngang:** những điều bạn dặn đã nằm sẵn trong file kế hoạch, kèm lý do,
   nên phiên sau không phải hỏi lại.
3. **Bạn bảo "làm nhanh lên":** việc chỉ mất một hai phút thì vẫn một agent làm. Mình đã đo,
   chia cho ba agent không nhanh hơn đáng kể mà tốn gấp 2 đến 3 lần.

Bản 0.8.0 đang cài trên máy bạn chưa có những thay đổi này.

> Các lệnh kiểm tra bên dưới chạy trong **Git Bash**, tại thư mục gốc của dự án. Chúng không gửi gì
> ra mạng và không sửa file nào của dự án.

## 1. Mất mạng thì dừng sớm

### Trước đây hỏng ở đâu

Bạn giao cho Codex viết một phần code. Đang làm thì rớt mạng. Codex không thoát, nó cứ thử kết nối lại.
Script gọi Codex, tên là `tt_run.sh`, không biết chuyện đó nên ngồi chờ đủ 30 phút. Sau đó nó
còn cho Codex nghỉ thêm một tiếng, vì tưởng Codex hết hạn mức sử dụng.

### Bây giờ

```text
rớt mạng ──> Codex tự ghi "Reconnecting..." ──> script thấy dòng đó lặp lại ──> dừng Codex
              (khoảng 5 phút sau)                                              giữ file đang làm dở
                                                                               5 phút sau gọi lại được
```

### Đoạn code làm việc đó

Script đọc nhật ký của Codex và tìm đúng dòng báo mất kết nối:

[tt_run.sh, dòng 380](../../skills/tientien-mode/scripts/tt_run.sh#L380)

```sh
    on == "codex" && /^ERROR: Reconnecting\.\.\./ { last = "lost"; next }
```

Thấy dòng đó một lần thì chưa dừng, vì có thể Codex chỉ đang đọc một file có chứa câu ấy. Script xem
nhật ký 5 giây một lần, và chỉ dừng Codex khi câu đó vẫn lặp lại sau 3 lần xem, tức 15 giây:

[tt_run.sh, dòng 417](../../skills/tientien-mode/scripts/tt_run.sh#L417)

```sh
          [ "$ON" = claude ] || [ $((turn - first)) -lt 3 ] || stop=${stop:-lost}
```

Claude chỉ báo một lần rồi im, nên với Claude script chờ thêm 2 phút không có gì mới rồi mới dừng.

Cuối cùng là thời gian nghỉ trước khi gọi lại, tính bằng giây. Mất mạng nghỉ 300 giây, lý do khác nghỉ
3600 giây:

[tt_run.sh, dòng 274](../../skills/tientien-mode/scripts/tt_run.sh#L274)

```sh
    case $why in "connection lost"*) rest=300 ;; *) rest=3600 ;; esac
```

### Tự kiểm tra

**Nhanh, dưới 1 giây.** Lấy hàm `connection` từ code thật rồi cho nó đọc hai nhật ký giả:

```sh
eval "$(sed -n '/^connection() {/,/^}/p' skills/tientien-mode/scripts/tt_run.sh)"
ON=codex; TEMP=$(mktemp -d)
echo 'ERROR: Reconnecting... 2/5' > "$TEMP/log"; connection 1 99
echo 'dang chay test, chua xong' > "$TEMP/log"; connection 1 99
```

Kết quả đúng là:

```text
lost
other
```

Bạn có thể đổi câu trong `echo` để thử trường hợp khác.

**Đầy đủ, khoảng 35 giây.** Chạy cả `tt_run.sh` với một Codex giả. Kết quả đúng là `7 passed`:

```sh
uv run pytest -q -n 6 tests/test_tt_run.py -k "healthy_run or costs_minutes or out_of_quota_still or may_not_touch_counts"
```

### Đã thử với mạng thật chưa?

Rồi, mỗi trường hợp một hai lần, bằng cách ngắt mạng khi agent đang viết code:

| Trường hợp | Kết quả |
|---|---|
| Codex mất mạng (2 lần) | Dừng sau 358 và 354 giây, file dở còn nguyên |
| Claude mất mạng (1 lần) | Dừng sau 310 giây, file dở còn nguyên |
| Mạng tốt, Codex chạy một lệnh im lặng 485 giây | Không bị dừng nhầm |

## 2. Tắt ngang vẫn nhớ lời bạn dặn

### Trước đây hỏng ở đâu

Trong lần thử trước, một phiên bị tắt khi đang làm. Phiên sau mở kế hoạch ra làm tiếp, nhưng trong 10
điều đã dặn thì có 2 điều mất lý do. Nó biết phải làm gì mà không biết vì sao, nên dễ sửa
ngược ý bạn.

### Bây giờ

Agent phải ghi lời bạn dặn và lý do vào kế hoạch **trước khi sửa file đầu tiên**. Bạn không nêu lý do thì nó
ghi "không nêu lý do", không được tự nghĩ ra.

Phần này là một câu hướng dẫn cho agent, không phải code:

[autonomy.md, dòng 18](../../skills/tientien-mode/core/autonomy.md#L18)

```text
- **Reasons first.** A session can die without a pause, and what only the conversation
  knows dies with it. So before the first write of medium or large work the plan holds
  each thing the user said that decides something (a choice, a limit, a no), with the
  reason they gave, in their words; no reason given: say so, never make one up. A later
  one goes in before the next write.
```

### Tự kiểm tra

Không có lệnh nào chứng minh được agent sẽ luôn nghe theo. Cách kiểm tra thực tế: giao một việc cỡ vừa, rồi
mở kế hoạch trong `docs/plans/active/` xem mục `Decisions` có đúng lời bạn không.

Mình đã thử tắt ngang hai lần, mỗi chiều một lần: Claude đang làm thì Codex làm tiếp, và ngược lại. Cả hai
lần phiên sau đều nhớ đủ 10/10 điều kèm lý do, rồi làm xong việc.

## 3. Việc nhỏ thì không chia

### Câu hỏi

Khi bạn cần nhanh, có nên chia việc cho nhiều agent không? Trước đây chưa ai đo, nên agent chỉ đoán.

### Kết quả đo

Cùng một việc, cho một agent làm và cho một agent chính cùng ba agent phụ làm. Đây là số của Claude, mỗi ô
gồm hai lần chạy:

| Việc | Một agent | Chia ba | Tốn hơn |
|---|---|---|---|
| Sửa 6 lỗi không liên quan nhau | 94 và 100 giây | 96 và 93 giây | 2,6 và 2,1 lần |
| Một thay đổi chạy qua 6 file | 71 và 76 giây | 122 và 128 giây | 3,1 và 1,9 lần |

Agent phụ phải đọc lại từ đầu, còn agent chính phải chờ rồi ghép kết quả. Với việc một hai phút, phần đó
ăn hết thời gian tiết kiệm được. Codex chỉ có một cặp số cho việc đầu tiên: 127 và 118 giây.

Vì vậy agent được dặn cứ để một agent làm, và nói lý do trong một dòng:

[agents.md, dòng 169](../../skills/tientien-mode/references/agents.md#L169)

```text
- "Make it fast": still one agent for work that one agent ends in about two minutes. Say
```

### Tự kiểm tra

Xem số gốc của từng lần chạy, dưới 1 giây:

```sh
grep claude evals/results/2026-12-31-split/runs.jsonl | grep -o '"run": "[^"]*"\|"seconds": [0-9]*' | paste - -
```

Có 8 dòng. `one` là một agent, `three` là chia ba, `separate` là 6 lỗi riêng, `coupled` là thay đổi qua 6
file. Dòng đầu phải là `claude-coupled-one-1` với 71 giây.

## Những quyết định bạn nên biết

- **Không dừng chỉ vì im lặng quá lâu.** Một bộ test chạy 8 phút cũng im lặng, dừng nó là mất
  việc. Đổi lại, nếu bản Codex mới đổi câu "Reconnecting" thì script lại chờ 30 phút như cũ.
- **Giữ một agent làm mặc định.** Trước khi đo đã đặt mức: phải nhanh hơn ít nhất 30% ở cả hai lần thì mới
  chia. Không cặp nào đạt.
- **Việc dài thì hỏi bạn.** Agent nêu các phần tách được và chi phí tăng thêm, bạn chọn.

Muốn bỏ thay đổi 1 và 2: `git revert ec882e3`. Muốn bỏ thay đổi 3: xóa mục "Make it fast" trong
`agents.md`. Không có gì khó hoàn tác.

## Những gì chưa chắc

- **Việc dài cả tiếng có nên chia không:** chưa đo.
- **Chia việc có làm code tốt hơn không:** không biết, vì đề quá dễ, lần chạy xong nào cũng đúng hết.
- **Mốc 15 giây của Codex:** hai lần ngắt mạng thật dùng mốc dài hơn. Mốc này mới được thử bằng nhật ký phát lại.
- **Claude mất mạng:** lần thử thật dừng đúng lúc nhưng trả về sai mã kết thúc, do lỗi của bộ thử. Mã đúng
  mới được kiểm tra bằng Claude giả.
- **macOS và Linux:** chưa chạy.
- **Một lỗi còn mở:** bước kiểm tra phạm vi có thể báo "không file nào bị sửa" khi git không đọc được file.
  Bước sau vẫn chặn được nếu agent báo đã xong. Ghi trong
  [danh sách lỗi](../plans/active/known-defects.md), mã D56.

## Thử xem đã hiểu chưa

1. Codex đang chạy một bộ test dài 8 phút, không in gì. Script có dừng nó không?
2. Codex mở một file có sẵn dòng `ERROR: Reconnecting... 2/5`. Có bị dừng không?
3. Bạn nhờ sửa gấp hai lỗi nhỏ. Agent có chia việc không?

<details>
<summary>Đáp án</summary>

1. Không. Script chỉ tin dòng báo mất kết nối, không tính im lặng.
2. Không. Dòng đó chỉ hiện một lần, còn script cần thấy nó lặp lại sau 15 giây.
3. Không. Một agent làm, và nói lý do trong một dòng.

</details>

## Muốn xem kỹ hơn

- [Kế hoạch của đợt này](../plans/active/steady-and-fast.md): agent nào làm gì, review tìm ra gì, đã dùng
  bao nhiêu phiên.
- [Cách đo và giới hạn của phép đo](../research/prior-art.md#418-one-agent-against-three-measured-here).
- Bốn commit: `b3fab49` bạn duyệt, `ec882e3` thay đổi 1 và 2, `d724224` chốt đề đo, `6f83b5f` kết quả đo.
