# Quy trình Backup

> **Đây là tài liệu QUAN TRỌNG NHẤT của dự án.** Mọi thứ khác có thể làm lại, dữ liệu mất là mất mãi.

## Nguyên tắc 3-2-1

Tất cả nội dung phải tồn tại ở **3 nơi**, trên **2 loại lưu trữ khác nhau**, và **1 bản offsite** (nơi khác về địa lý).

### Sơ đồ backup

```
Nguồn (bạn làm việc)
    ├─→ GitHub (cloud, public)        [Bản chính]
    ├─→ Cloudinary (cloud, private)   [Media]
    └─→ Ổ cứng vật lý                  [Bản backup]
            ├─ Ổ A: bạn giữ
            └─ Ổ B: gửi mục sư / người khác cách bạn >100km
```

## Lịch backup

### Hàng tuần (tự động)

GitHub Actions tự động chạy mỗi tuần (Chủ nhật):
- Tạo snapshot toàn bộ repo
- Verify SHA256 của các media file
- Email kết quả về cho bạn

File: `.github/workflows/weekly-backup.yml` (sẽ tạo trong Phase 1)

### Hàng tháng (bán tự động — bạn chạy)

Chạy script:
```bash
python3 scripts/backup-cloudinary.py --output /path/to/external-drive/backup-YYYY-MM/
```

Script này sẽ:
- Download toàn bộ MP3/PDF từ Cloudinary về ổ cứng
- Verify SHA256 từng file
- Tạo file `manifest.json` ghi danh sách + checksum
- Báo cáo file nào bị thiếu/hỏng

### Hàng quý (3 tháng/lần)

1. Verify ổ cứng A của bạn: cắm ra, kiểm tra đọc được, copy thử vài file
2. Tạo bản backup full (code + content + media) lên ổ cứng A
3. Gửi bản copy về cho người giữ ổ cứng B

### Hàng năm

1. Tạo **GitHub Release** với toàn bộ snapshot (zipped)
2. Update tài liệu `docs/` nếu có thay đổi
3. Test khôi phục từ ổ cứng B (giả lập tình huống bạn mất hết)

## Khi có người mới (cộng tác viên / kế thừa)

Yêu cầu họ:
1. Clone repo về máy của họ → đó là backup thứ N+1
2. Hướng dẫn họ chạy `scripts/backup-cloudinary.py` 1 lần để có bản full

## Tình huống khẩn cấp

### Tình huống 1: GitHub xóa repo (DMCA, vi phạm ToS)

1. **Đừng hoảng** — bạn vẫn có local clone
2. Tạo repo mới trên **GitLab** hoặc **Codeberg**
3. `git remote set-url origin [URL mới]` và push
4. Cập nhật `docs/MIGRATION.md`

### Tình huống 2: Cloudinary đổi free tier / khóa account

1. Nếu còn truy cập: chạy `backup-cloudinary.py` ngay
2. Migrate sang **Cloudflare R2** hoặc **Bunny CDN**
3. Update URL trong JSON metadata (script `scripts/migrate-urls.py` sẽ tạo)
4. Đây là lý do JSON dùng `url` đầy đủ chứ không dùng `cloudinary_id` only

### Tình huống 3: Bạn không thể tiếp tục dự án

Người kế thừa cần:
1. Quyền truy cập GitHub repo (transfer hoặc add admin)
2. Cloudinary credentials (lưu trong password manager riêng, share key)
3. Cloudflare credentials (cho domain + Pages)
4. Domain registrar login
5. Ổ cứng vật lý (B đang được giữ ở đâu)

**Lưu credentials ở đâu:**
- KHÔNG lưu trong Git
- Dùng [Bitwarden](https://bitwarden.com) (free, open source)
- Tạo organization, mời người kế thừa với quyền view
- Ghi trong di chúc / nhật ký dự án vị trí của master password

## Checklist setup ban đầu

- [ ] GitHub repo public, có description rõ ràng
- [ ] Cloudinary account, folder structure đã tạo
- [ ] Cloudflare account cho domain + Pages
- [ ] Mua ổ cứng A (khuyến nghị 1TB HDD, không SSD vì lưu lâu)
- [ ] Mua ổ cứng B (giống A)
- [ ] Tìm người tin cậy giữ ổ cứng B
- [ ] Setup Bitwarden / password manager
- [ ] Lịch nhắc backup hàng tháng trên điện thoại

## Cảnh báo

- **KHÔNG** dùng Google Drive / Dropbox cá nhân làm primary backup — họ có thể khóa account
- **KHÔNG** dùng SSD để lưu lâu (>5 năm) — SSD mất dữ liệu khi không cắm điện
- **KHÔNG** dùng RAID làm thay thế backup — RAID không phải backup
- **KHÔNG** tin một dịch vụ "free forever" nào — chuẩn bị migration plan từ đầu
