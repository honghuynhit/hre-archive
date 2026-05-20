# Font tiếng H'rê

Tài liệu này hướng dẫn cách dùng font H'rê trong dự án.

## Thông tin font hiện tại

- **Tên font:** [Bạn điền tên file font ở đây]
- **File:** `web/public/fonts/[ten-font].ttf` (hoặc .otf, .woff2)
- **Nguồn:** [Mục sư X cung cấp / Tải từ đâu]
- **License:** [Cần điền — quan trọng cho việc redistribute]
- **Loại:** Unicode chuẩn (đã verify)

## Kiểm tra font là Unicode hay legacy

### Cách kiểm tra nhanh

1. Mở Word, gõ một câu tiếng H'rê dùng font bạn có
2. Copy đoạn text đó
3. Paste vào Notepad (Windows) hoặc TextEdit plain text mode (Mac)
4. **Nếu vẫn ra chữ H'rê đúng** → Font Unicode ✓
5. **Nếu ra ký tự lạ hoặc tiếng Anh** → Font legacy ✗

Bạn đã xác nhận font của mình là Unicode chuẩn, nên có thể yên tâm.

## Cách embed font vào website Nuxt

### Bước 1: Convert font sang web format

Web nên dùng **WOFF2** (nhẹ nhất, modern browsers hỗ trợ tất cả):

```bash
# Cài woff2 tool (Ubuntu/Mac)
sudo apt install woff2  # hoặc brew install woff2

# Convert
woff2_compress your-font.ttf
# Output: your-font.woff2
```

Nếu không có command line tool, dùng web converter:
- https://www.fontsquirrel.com/tools/webfont-generator
- Chọn "Optimal" mode

### Bước 2: Đặt font vào dự án

```
web/
└── public/
    └── fonts/
        ├── hre-font.woff2
        └── hre-font.ttf       (fallback cho browser cũ)
```

### Bước 3: Khai báo trong CSS

Trong `web/assets/css/main.css`:

```css
@font-face {
  font-family: 'HreFont';
  src: url('/fonts/hre-font.woff2') format('woff2'),
       url('/fonts/hre-font.ttf') format('truetype');
  font-display: swap;  /* Hiển thị fallback trước, swap khi font load xong */
  font-weight: normal;
  font-style: normal;
}

/* Áp dụng cho text H'rê */
.hre-text,
[lang="hre"] {
  font-family: 'HreFont', 'Charis SIL', 'Gentium Plus', serif;
  /* Fallback chain: nếu HreFont không load được, dùng Charis SIL, rồi Gentium Plus */
}
```

### Bước 4: Dùng trong Vue component

```vue
<template>
  <!-- Cách 1: dùng class -->
  <div class="hre-text">{{ song.title.hre }}</div>

  <!-- Cách 2: dùng lang attribute (chuẩn HTML, ưu tiên) -->
  <div lang="hre">{{ song.title.hre }}</div>

  <!-- Cách 3: cho lyrics -->
  <pre lang="hre" class="lyrics">{{ lyrics }}</pre>
</template>
```

## Vấn đề thường gặp

### Font không hiển thị trên iPhone

iOS Safari có cache font khắt khe. Thử:
- Clear Safari cache
- Verify file `.woff2` accessible: https://your-site.com/fonts/hre-font.woff2 (phải tải được)
- Check console: có lỗi CORS không?

### Font hiển thị chữ vuông □ □ □

Có 2 nguyên nhân:
1. **Font chưa load** → check Network tab, file có 404 không
2. **Ký tự không có trong font** → font có thể không cover hết Unicode range của H'rê

Để debug ký tự thiếu:
```javascript
// Trong browser console
document.fonts.ready.then(() => {
  console.log([...document.fonts].map(f => f.family));
});
```

### Font load chậm

- Subset font: bỏ các ký tự không dùng (Trung, Nhật, Hàn...) — giảm 80% kích thước
- Tool: https://transfonter.org/ với option "Latin Extended" + custom characters từ corpus H'rê

### Font copyright

Trước khi deploy public, đảm bảo:
- Font có **OFL license** (Open Font License) hoặc tương đương cho phép web embedding
- Nếu font do mục sư tạo riêng → xin permission redistribute
- Nếu là font thương mại → KHÔNG embed (vi phạm license)

## Test font

Sau khi embed, test với các trường hợp:
- [ ] Hiển thị đúng trên Chrome (desktop + mobile)
- [ ] Hiển thị đúng trên Safari iOS
- [ ] Hiển thị đúng trên Firefox
- [ ] Copy-paste text H'rê → ra đúng ký tự (không phải hình)
- [ ] Ctrl+F tìm text H'rê → tìm được
- [ ] Google index được (test sau khi deploy, kiểm tra cache: search:your-site.com)

## Backup font

Lưu file font gốc vào `permissions/font/` cùng với:
- Tên người tạo
- License (text file)
- Email/văn bản permission từ tác giả

Đây là tài sản quan trọng — mất font là không hiển thị được nội dung.
