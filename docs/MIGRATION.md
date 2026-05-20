# Khi cần Migrate dịch vụ

Tài liệu này hướng dẫn cách chuyển dự án sang dịch vụ khác khi cần thiết.

## Khi nào cần migrate?

- Dịch vụ thay đổi free tier → trở thành quá đắt
- Dịch vụ khóa account / xóa repo
- Dịch vụ ngừng hoạt động
- Bạn muốn thử dịch vụ tốt hơn

## Bảng migration paths

### Cloudinary (media files) → các option khác

| Đích | Free tier | Khó dễ | Ghi chú |
|------|-----------|--------|---------|
| **Cloudflare R2** | 10GB + unlimited bandwidth | Trung bình | Tốt nhất cho dài hạn |
| **Bunny CDN** | $0.01/GB | Dễ | Pay-as-you-go, rẻ |
| **Backblaze B2** | 10GB + 1GB/day bandwidth | Trung bình | Backup tốt |
| **AWS S3** | 5GB (12 tháng) | Khó | Không khuyến nghị (đắt egress) |

**Cách migrate từ Cloudinary:**

```bash
# Bước 1: Download tất cả về local
python3 scripts/backup-cloudinary.py --output ./migration-temp/

# Bước 2: Upload lên dịch vụ mới
# (script cụ thể tùy đích, sẽ viết khi cần)

# Bước 3: Update URLs trong JSON
python3 scripts/migrate-urls.py \
  --from "https://res.cloudinary.com/..." \
  --to "https://new-cdn.com/..."

# Bước 4: Verify
python3 scripts/validate.py

# Bước 5: Commit
git add content/
git commit -m "Migrate media from Cloudinary to [new service]"
```

### GitHub → GitLab / Codeberg

Nếu GitHub xóa repo hoặc khóa account:

```bash
# Bước 1: Tạo repo mới trên GitLab.com hoặc Codeberg.org
# (qua web UI)

# Bước 2: Update remote
git remote set-url origin https://gitlab.com/your-username/hre-archive.git

# Bước 3: Push tất cả
git push -u origin --all
git push origin --tags

# Bước 4: Update các link trong docs/
```

**Lưu ý:** GitHub Actions sẽ không chạy nữa. Phải migrate sang:
- GitLab CI/CD (tương đương)
- Codeberg dùng Forgejo Actions (đang phát triển)

### Cloudflare Pages → Netlify / Vercel

Tất cả đều support static site Nuxt, migration đơn giản:

1. Tạo account mới trên Netlify/Vercel
2. Connect Git repo
3. Set build command: `cd web && npm run generate`
4. Set publish directory: `web/.output/public`
5. Update DNS record của domain trỏ về service mới

## Nguyên tắc thiết kế giúp migration dễ

Đây là lý do tại sao tôi đề xuất các quy tắc sau:

### 1. URL đầy đủ trong JSON, không chỉ ID

❌ Sai:
```json
{ "audio": { "cloudinary_id": "songs/001-abc" } }
```

✓ Đúng:
```json
{
  "audio": {
    "cloudinary_id": "songs/001-abc",
    "url": "https://res.cloudinary.com/.../songs/001-abc.mp3"
  }
}
```

Lý do: nếu chỉ có ID, phải hardcode "cloudinary.com" trong code. Có URL đầy đủ → chỉ update URL.

### 2. Tách content và code

Content trong `content/`, code trong `web/`. Migrate hosting không ảnh hưởng content.

### 3. SHA256 trong metadata

Khi migrate file, có thể verify file mới giống file cũ.

### 4. Plain text lyrics

`.txt` không phụ thuộc database, dịch vụ. 50 năm sau vẫn đọc được.

## Disaster recovery checklist

Nếu một ngày mở email thấy "Your account has been suspended":

- [ ] Đừng panic, bạn có local clone
- [ ] Liên hệ support trước (đôi khi là nhầm lẫn)
- [ ] Download mọi thứ còn truy cập được ngay
- [ ] Bắt đầu migration theo bảng ở trên
- [ ] Update docs/README.md với URL/service mới
- [ ] Thông báo cho cộng tác viên / người dùng
- [ ] Post-mortem: vì sao bị, làm sao tránh lần sau

## Migration thử nghiệm

Mỗi 12 tháng, làm một **migration drill** (diễn tập):
1. Tạo account thử trên dịch vụ thay thế
2. Migrate 5-10 file thử
3. Đo thời gian, ghi lại quy trình
4. Update docs này nếu có thay đổi

Lý do: khi thật sự cần migrate, bạn đang stress. Đã làm trước rồi sẽ tự tin hơn.
