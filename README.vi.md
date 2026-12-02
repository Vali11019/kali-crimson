# Kali Crimson

[English](README.md)

Profile SSH **Student@Kali** trên Windows Terminal dùng bảng màu **Crimson Operations**, font JetBrainsMono Nerd Font cỡ 14 và màu đỏ Crimson cho con trỏ và tab. Có thể dùng một ảnh PNG cục bộ làm icon và watermark. Watermark căn góc dưới bên phải, co giãn giữ tỷ lệ và có độ mờ 25%.

![Terminal SSH Student@Kali với prompt Crimson và banner Fastfetch](screenshots/terminal-preview.png)

Ảnh xem trước có icon và watermark tùy chọn. Ảnh gốc có quyền sử dụng riêng với theme theo giấy phép MIT.

## Windows

Cài Windows Terminal, PowerShell 7, OpenSSH Client và JetBrainsMono Nerd Font. Chạy các lệnh bên dưới bằng PowerShell 7 tại thư mục repo. Thay tài khoản và tên máy mẫu bằng thông tin SSH của bạn.

```powershell
./scripts/install-windows.ps1 -SshUser student -SshHost kali.example -AssetPath './kali-red-sticker-empty.png'
```

Bỏ `-AssetPath` nếu muốn dùng profile không có ảnh. Khởi động lại Windows Terminal rồi mở **Student@Kali** từ menu thả xuống. Script cài một fragment JSON cho tài khoản hiện tại và dừng nếu phát hiện mục trùng trong các file cấu hình Terminal tiêu chuẩn. Nếu đã có profile gốc, bạn có thể tiếp tục sử dụng profile đó. Thêm `-WhatIf` để xem trước thao tác cài hoặc gỡ.

```powershell
./scripts/uninstall-windows.ps1
```

Nếu Terminal đã lưu tùy chỉnh riêng cho profile từ fragment, bạn có thể quản lý chúng trong giao diện Settings. [Tài liệu về JSON fragment của Windows Terminal](https://learn.microsoft.com/en-us/windows/terminal/json-fragment-extensions)

## Kali

Trên Kali, cài Zsh, Python 3 và Fastfetch rồi chạy lệnh sau từ thư mục repo bằng tài khoản thường. Phiên SSH cần dùng Zsh làm shell tương tác.

```bash
python3 scripts/kali-crimson.py install
```

Script thêm một khối nạp theme có đánh dấu vào file khởi động Zsh và tạo bản sao lưu cạnh file đó. Prompt và cấu hình Fastfetch được đặt trong `~/.local/share/kali-crimson`. Nếu đã cài Crimson thủ công, bạn có thể tiếp tục dùng cấu hình hiện có. Để chuyển sang bản cài bằng script, hãy sao lưu file khởi động rồi bỏ khối Crimson cũ.

Kết nối lại qua SSH để thấy prompt và banner. Fastfetch dùng logo Kali tích hợp. Dòng `NETWORK` hiển thị thông tin mạng thực tế, nên hãy che dòng đó và các chi tiết nhận diện máy khi chia sẻ ảnh chụp.

```bash
python3 scripts/kali-crimson.py uninstall
```

Lệnh gỡ xóa khối đánh dấu và các file theme đã cài. Script dừng nếu phát hiện các file theme đã được chỉnh sửa. Nếu Zsh dùng file khởi động ở vị trí khác, thêm `--zshrc /duong/dan/.zshrc` vào cả hai lệnh.

## Giấy phép và hình ảnh

Giấy phép MIT áp dụng cho mã, cấu hình và tài liệu tự viết của repo. Hãy chuẩn bị PNG riêng và truyền đường dẫn khi cài. Giấy phép MIT không áp dụng cho hình minh họa xuất hiện trong ảnh xem trước.
