# Quy trình thêm nội dung mới (INGEST)

Tài liệu này hướng dẫn cách thêm một bài hát hoặc một cuốn sách vào kho lưu trữ.

## Nguyên tắc cốt lõi

1. **Không bao giờ commit file MP3/PDF lớn vào Git** — chỉ commit metadata JSON
2. **Mỗi nội dung phải có permission** trước khi public
3. **Đặt tên file theo convention**, không dùng dấu tiếng Việt/H'rê
4. **Validate trước khi commit** — chạy `scripts/validate.py`

## Phần 1: Thêm một bài hát

### Bước 1: Chuẩn bị file gốc

Bạn cần có:
- File MP3 (khuyến nghị bitrate **96kbps**, mono nếu là acapella)
- Lời bài hát đã type sẵn (tiếng H'rê Unicode)
- Permission từ mục sư/người dịch (email hoặc văn bản scan)

### Bước 2: Đặt ID và slug

- **ID**: Số thứ tự 3 chữ số (001, 002, ..., 999)
- **slug**: Tên file không dấu, viết thường, gạch ngang
  - Đúng: `bai-ca-ngoi-khen`, `chua-yeu-toi`
  - Sai: `bài-ca-ngợi-khen`, `Chua Yeu Toi`, `bai_ca_ngoi_khen`

Kiểm tra ID đã dùng chưa: `ls content/songs/ | head -20`

### Bước 3: Upload MP3 lên Cloudinary

1. Login vào Cloudinary dashboard
2. Vào folder `hre-archive/songs/`
3. Upload file với tên: `[ID]-[slug].mp3`
   - Ví dụ: `015-chua-yeu-toi.mp3`
4. Sau khi upload, copy URL từ Cloudinary

**Cài đặt upload preset (làm 1 lần):**
- Format: giữ nguyên MP3
- Quality: 90
- Folder: `hre-archive/songs`
- Use filename: yes
- Unique filename: no

### Bước 4: Tạo file JSON metadata

Copy file mẫu:
```bash
cp content/songs/001-bai-ca-mau.json content/songs/015-chua-yeu-toi.json
```

Mở file mới và điền:
- `id`: "015"
- `slug`: "chua-yeu-toi"
- `title.hre`, `title.vi`, `title.en`: tên bài hát 3 ngôn ngữ
- `original.*`: thông tin bài gốc (tác giả, năm, public domain hay không)
- `translation.*`: thông tin về người dịch
- `topics`: chọn từ danh sách chuẩn (xem cuối file)
- `media.audio.url`: dán URL Cloudinary
- `media.audio.duration_seconds`: độ dài bài hát (giây)
- `media.audio.size_bytes`: dung lượng file MP3
- `media.audio.sha256`: chạy `sha256sum file.mp3` để lấy

### Bước 5: Tạo file lyrics

Copy file mẫu:
```bash
cp content/songs/001-bai-ca-mau.txt content/songs/015-chua-yeu-toi.txt
```

Quy tắc viết lyrics:
- **Plain text, UTF-8**, không dùng Word
- Dùng `[Verse 1]`, `[Verse 2]`, `[Chorus]` để đánh dấu phần
- Dòng `#` ở đầu là comment, không hiển thị
- Dòng trống = ngắt đoạn
- Không có ký tự đặc biệt nào ngoài chữ H'rê và dấu câu cơ bản

### Bước 6: Lưu permission

Lưu thư đồng ý vào `permissions/songs/[ID]-[slug].pdf` hoặc `.eml`

Nếu là email: export ra `.eml` từ Gmail (View raw → Save as)

### Bước 7: Validate và commit

```bash
python3 scripts/validate.py content/songs/015-chua-yeu-toi.json
```

Nếu OK, commit với message rõ ràng:
```bash
git add content/songs/015-* permissions/songs/015-*
git commit -m "Add song 015: Chúa yêu tôi"
git push
```

## Phần 2: Thêm một cuốn sách

Quy trình tương tự bài hát nhưng:

1. Upload PDF lên Cloudinary folder `hre-archive/books/`
2. Tạo cover image (chụp/screenshot trang bìa) → upload riêng
3. Điền schema sách trong `content/books/`
4. **Quan trọng**: ghi rõ trạng thái OCR
   - `"status": "pending"` nếu chưa OCR
   - `"status": "ai-ocr-done"` nếu đã dùng AI OCR
   - `"status": "human-verified"` nếu đã có người đối chiếu

## Phần 3: Danh sách chủ đề chuẩn (topics)

Dùng các từ khóa tiếng Anh dưới đây, không tự bịa thêm. Nếu cần thêm topic mới, mở issue trên GitHub.

**Phụng vụ (worship):**
- `praise`, `worship`, `thanksgiving`, `confession`, `dedication`

**Mùa lễ (occasions):**
- `christmas`, `easter`, `pentecost`, `harvest-festival`, `new-year`

**Chủ đề tâm linh:**
- `salvation`, `grace`, `faith`, `hope`, `love`, `comfort`, `peace`
- `prayer`, `holy-spirit`, `baptism`, `communion`

**Sự kiện đời sống:**
- `wedding`, `funeral`, `birthday`, `baby-dedication`

**Kinh thánh:**
- `psalms`, `gospels`, `parables`

## Phần 4: Lỗi thường gặp

### "Validation failed: file not found"
→ Bạn chưa tạo file `.txt` tương ứng với `.json`. Tạo cả 2 file.

### "Permission file missing"
→ Phải có file permission trước khi set `status: published`. Nếu chưa có thì set `status: draft`.

### Font H'rê hiển thị thành ô vuông
→ Đọc `docs/FONT.md`

### MP3 quá lớn (>5MB cho 1 bài)
→ Re-encode về 96kbps mono trước khi upload. Xem `docs/AUDIO-ENCODING.md`.

## Phần 5: Checklist trước khi commit

- [ ] File JSON parse được (validate.py pass)
- [ ] File TXT có lyrics đầy đủ, UTF-8
- [ ] MP3/PDF đã lên Cloudinary, URL hoạt động
- [ ] Permission file đã lưu
- [ ] SHA256 đã tính và điền vào JSON
- [ ] Slug không có dấu, không khoảng trắng
- [ ] Topics chọn từ danh sách chuẩn
- [ ] Commit message rõ ràng: `Add song NNN: Tên bài`
