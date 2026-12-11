# Speaking từng bước

Trang luyện nói tiếng Anh trên điện thoại, từ cụm 2–3 từ đến IELTS Speaking Part 3.

Mở: https://joyfulsteps.github.io/english-speaking-steps/ (dùng Chrome, rồi **Thêm vào màn hình chính**).

## Có gì

| Bậc | Nội dung | Số lượng | Audio |
|---|---|---|---|
| 1 | Cụm 2–3 từ | 6 bài × 10 câu | Jon |
| 2 | Câu 4–5 từ | 10 bài × 10 câu | Jon |
| 3 | Câu 6–8 từ | 10 bài × 10 câu | Jon |
| 4 | Câu 9–14 từ, ngắt cụm | 8 bài × 10 câu | Jon |
| 5 | Part 1 | 12 chủ đề × 5 câu hỏi | Alice hỏi, Chris đọc câu mẫu |
| 6 | Part 2 | 9 chuyện | Chris (một phần) |
| 7 | Part 3 | 8 chủ đề × 5 câu hỏi | Alice hỏi (câu mẫu chưa có audio) |

Mỗi bài ở bậc 1–4 có thêm 2 câu "nói ý của bạn". Mục **Tra cứu**: câu đệm, nói vòng, cảm xúc, ngữ pháp, ngữ điệu, 757 thẻ và tóm tắt 32 bài.

Bản ghi âm **không được lưu và không gửi đi đâu** (trừ khi bấm Gửi). Trang không chấm điểm. Tiến độ lưu trong trình duyệt của máy đang dùng.

## Sinh nốt audio còn thiếu

Key đọc từ biến môi trường `ELEVENLABS_API_KEY`. Không ghi key vào file nào.

```powershell
python _src/gen_audio.py          # chạy thử: xem còn thiếu bao nhiêu
python _src/gen_audio.py --yes    # sinh thật, hết credit thì tự dừng, lần sau chạy tiếp
python _src/build.py              # dựng lại trang
git add -A; git commit -m "Add audio"; git push
```

- Model: `eleven_v4` (tốt nhất, khoảng 0,8 credit/ký tự với key hiện tại).
- Chris và Alice là giọng mặc định của ElevenLabs, **hết hạn 31/12/2026**. File đã tạo vẫn dùng được. Sau ngày đó phải đổi `VOICES` trong `_src/gen_audio.py`.
- Đổi giọng hoặc model thì tên file đổi theo, nên chỉ đổi khi muốn sinh lại.

## Sửa nội dung

| Muốn sửa | File | Chạy |
|---|---|---|
| Câu bậc 1–4 | `_src/curate.py` (cần `pool.json`: chạy `_src/make_pool.py`) | `curate.py` → `build.py` |
| Part 1, 2, 3 | `_src/parts_src.py` | `parts_src.py` → `gen_audio.py` → `build.py` |
| Tra cứu | `_src/ref_src.py` | `ref_src.py` → `build.py` |
| Giao diện | `_src/template.html`, `_src/dsp.js` (hình âm thanh) | `build.py` |

Sửa chữ trong câu mẫu đã có audio thì audio cũ không khớp nữa, phải sinh lại.

Phiên âm lấy từ `typing-app/backend/connected.py`, đã bỏ các dạng *wanna, lemme, dunno* vì người học không luyện nói nhanh.
