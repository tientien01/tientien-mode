# 005: Mất mạng chỉ mất vài phút, và việc nhỏ thì một agent làm là đủ

Ngày 2026-12-31 · đọc khoảng 6 phút · **chưa được bạn chấp nhận** (chỉ bạn đổi được dòng này)

## Tóm tắt

Có ba thay đổi. "Agent" ở đây là trợ lý AI viết code cho bạn, như Claude hay Codex.

1. **Codex hoặc Claude mất mạng giữa chừng:** script phát hiện sau 5 đến 6 phút, thay vì chờ
   hết 30 phút.
2. **Cửa sổ chat với agent bị tắt giữa chừng:** những điều bạn dặn đã nằm sẵn trong file kế hoạch
   (ở `docs/plans/active/`), kèm lý do. Agent mở lên sau đọc file đó là làm tiếp được.
3. **Bạn bảo "làm nhanh lên":** việc chỉ mất một hai phút thì vẫn một agent làm. Mình đã đo,
   chia cho ba agent không nhanh hơn đáng kể mà tốn gấp 2 đến 3 lần.

Bản 0.8.0 đang cài trên máy bạn chưa có những thay đổi này.

> Các lệnh ở mục "Tự kiểm tra" chạy trong **Git Bash**, tại thư mục gốc của dự án. Chúng không gửi
> gì ra mạng và không sửa file nào của dự án.

## 1. Mất mạng thì dừng sớm

### Trước đây hỏng ở đâu

Bạn giao cho Codex viết một phần code. Đang làm thì rớt mạng. Codex không thoát, nó cứ thử kết nối lại.
Script gọi Codex, tên là `tt_run.sh`, không biết chuyện đó nên ngồi chờ đủ 30 phút. Sau đó nó
còn cho Codex nghỉ thêm một tiếng, vì tưởng tài khoản Codex đã hết lượt dùng.

### Bây giờ

```text
rớt mạng ──> Codex tự ghi "Reconnecting..." ──> script thấy dòng đó lặp lại ──> dừng Codex
              (khoảng 5 phút sau                                               giữ file đang làm dở
               khi rớt mạng)
```

Dừng rồi, script cho Codex nghỉ thêm 5 phút nữa mới gọi lại.

### Đoạn code làm việc đó

Script đọc nhật ký của Codex và tìm đúng dòng báo mất kết nối:

[tt_run.sh, dòng 380](../../skills/tientien-mode/scripts/tt_run.sh#L380)

```sh
    on == "codex" && /^ERROR: Reconnecting\.\.\./ { last = "lost"; next }
```

Thấy dòng đó một lần thì chưa dừng, vì có thể Codex chỉ đang đọc một file có chứa câu ấy. Script xem
nhật ký 5 giây một lần, và chỉ dừng khi Codex in thêm dòng đó ít nhất 15 giây (3 lần xem) sau lần đầu:

[tt_run.sh, dòng 417](../../skills/tientien-mode/scripts/tt_run.sh#L417)

```sh
          [ "$ON" = claude ] || [ $((turn - first)) -lt 3 ] || stop=${stop:-lost}
```

Claude chỉ báo một lần rồi im, nên với Claude, script dừng nếu 2 phút sau đó nó không ghi thêm gì.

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

**Đầy đủ, khoảng 35 giây.** Chạy cả `tt_run.sh`, với một chương trình nhỏ đóng vai Codex. Kết quả đúng là
`7 passed`. Hãy chạy lúc máy rảnh: có một test đo thời gian, máy đang bận thì nó có thể trượt.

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

Trong lần thử trước, một agent bị tắt khi đang làm. Agent sau mở kế hoạch ra làm tiếp, nhưng trong 10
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

<!-- no check: a rule for the agent, no command proves it -->

Không có lệnh nào chứng minh được agent sẽ luôn nghe theo. Cách kiểm tra thực tế: giao một việc phải sửa vài file, rồi
mở kế hoạch trong `docs/plans/active/` xem mục `Decisions` có đúng lời bạn không.

Mình đã thử tắt ngang hai lần, mỗi chiều một lần: Claude đang làm thì Codex làm tiếp, và ngược lại. Cả hai
lần agent sau đều nhớ đủ 10/10 điều kèm lý do, rồi làm xong việc.

## 3. Việc nhỏ thì không chia

### Câu hỏi

Khi bạn cần nhanh, có nên chia việc cho nhiều agent không? Trước đây chưa ai đo, nên agent chỉ đoán.

### Kết quả đo

Cùng một việc, làm theo hai cách: một agent làm hết, hoặc một agent chính giao cho ba agent phụ rồi ghép
lại. Đây là số của Claude, mỗi ô gồm hai lần chạy:

| Việc | Một agent | Chia cho ba | Chi phí khi chia, so với một agent |
|---|---|---|---|
| Sửa 6 lỗi không liên quan nhau | 94 và 100 giây | 96 và 93 giây | gấp 2,6 và 2,1 lần |
| Một thay đổi chạy qua 6 file | 71 và 76 giây | 122 và 128 giây | gấp 3,1 và 1,9 lần |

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
- **Giữ một agent làm mặc định.** Trước khi đo đã đặt mức: chia ba phải nhanh hơn ít nhất 30% ở cả hai lần
  thì mới chia. Không lần nào đạt, nhanh nhất là 7%.
- **Việc dài thì hỏi bạn.** Agent nêu các phần tách được và chi phí tăng thêm, bạn chọn.

**Muốn bỏ thay đổi 1 và 2**, chạy hai lệnh này khi không còn sửa đổi nào chưa commit. Lệnh đầu sẽ báo
xung đột ở 3 file ghi chép, lệnh sau giữ nguyên các ghi chép đó. Còn lại là phần code đã trở về như cũ,
chờ bạn commit:

```sh
git revert --no-commit ec882e3
git checkout HEAD -- CHANGELOG.md AGENTS.md docs
```

Mình đã thử hai lệnh trong một bản sao tạm, nhưng chưa chạy lại các test sau khi hoàn tác.

**Muốn bỏ thay đổi 3**, xóa gạch đầu dòng bắt đầu bằng "Make it fast" trong
[agents.md](../../skills/tientien-mode/references/agents.md#L169).

## Những gì chưa chắc

- **Việc dài cả tiếng có nên chia không:** chưa đo.
- **Chia việc có làm code tốt hơn không:** không biết, vì đề quá dễ, lần chạy xong nào cũng đúng hết.
- **Mốc 15 giây của Codex:** hai lần ngắt mạng thật dùng mốc dài hơn. Mốc này mới được
  thử bằng cách cho script đọc lại nhật ký đã ghi.
- **Claude mất mạng:** lần thử thật dừng đúng lúc nhưng báo sai lý do dừng, do lỗi trong chương
  trình dùng để thử. Lý do đúng mới được kiểm tra bằng một chương trình đóng vai Claude.
- **macOS và Linux:** chưa chạy.
- **Một lỗi còn mở:** sau mỗi lần giao việc, một script xem agent đã sửa những file nào. Nó có thể báo
  "không file nào bị sửa" khi git không đọc được file. Nếu agent báo đã xong thì `tt_run.sh` vẫn nhận ra. Ghi trong
  [danh sách lỗi](../plans/active/known-defects.md), mã D56.

## Thử xem đã hiểu chưa

1. Codex đang chạy một bộ test dài 8 phút, không in gì. Script có dừng nó không?
2. Codex mở một file có sẵn dòng `ERROR: Reconnecting... 2/5`, nên dòng đó hiện một lần trong nhật ký. Có
   bị dừng không?
3. Bạn nhờ sửa gấp hai lỗi nhỏ, mỗi lỗi chưa tới một phút. Agent có chia việc không?

<details>
<summary>Đáp án</summary>

1. Không. Script chỉ tin dòng báo mất kết nối, không tính im lặng.
2. Không. Script cần thấy dòng đó thêm lần nữa, ít nhất 15 giây sau.
3. Không. Một agent làm, và nói lý do trong một dòng.

</details>

## Muốn xem kỹ hơn

- [Kế hoạch của đợt này](../plans/completed/steady-and-fast.md): agent nào làm gì, người đọc lại code
  tìm ra lỗi gì, tốn bao nhiêu.
- [Cách đo và giới hạn của phép đo](../research/prior-art.md#418-one-agent-against-three-measured-here).
- Bốn commit: `b3fab49` bạn duyệt, `ec882e3` thay đổi 1 và 2, `d724224` viết sẵn bài đo trước khi chạy, `6f83b5f` kết quả đo.
