# Kali Crimson

[English](README.md)

Theme terminal tông Crimson gồm hai phiên bản dùng chung prompt Zsh và banner Fastfetch.

Cả hai phiên bản dùng **Crimson Ghost** làm prompt mặc định:

```text
kali@kali :: ~
❯❯
```

Bên phải hiển thị `● SSH` hoặc `● LOCAL` cùng đồng hồ 24 giờ (`HH:MM:SS`).
`EXIT:<mã>` chỉ hiện khi mã thoát khác 0 và biến mất sau lệnh thành công.
Tài khoản root dùng `❯#`. Các ảnh bên dưới hiển thị prompt cũ.

## Windows SSH Edition

Profile **Student@Kali** dùng Windows Terminal, bảng màu **Crimson Operations**, JetBrainsMono Nerd Font cỡ 14, con trỏ và tab màu Crimson. PNG cục bộ tùy chọn làm icon và watermark ở góc dưới bên phải, giữ tỷ lệ và độ mờ 25%.

![Windows SSH Edition](screenshots/terminal-preview.png)

Cài Windows Terminal, PowerShell 7, OpenSSH Client và JetBrainsMono Nerd Font. Chạy từ thư mục repo bằng PowerShell 7, thay tài khoản và host mẫu:

```powershell
./scripts/install-windows.ps1 -SshUser student -SshHost kali.example -AssetPath './kali-red-sticker-empty.png'
```

Chuẩn bị PNG riêng; bỏ `-AssetPath` nếu không dùng ảnh. Khởi động lại Terminal rồi chọn **Student@Kali**. Script tạo JSON fragment cho tài khoản hiện tại và dừng nếu phát hiện profile hoặc bảng màu trùng trong các file cấu hình tiêu chuẩn. Có thể giữ profile thủ công đang hoạt động; xử lý mục trùng trước khi dùng installer. Thêm `-WhatIf` để xem trước thao tác cài hoặc gỡ.

Trên máy Kali nhận SSH, cài Zsh, Python 3 và Fastfetch; dùng Zsh làm shell tương tác rồi chạy từ repo:

```bash
python3 scripts/kali-crimson.py install
# Gỡ theme shell trên máy Kali:
python3 scripts/kali-crimson.py uninstall
```

Helper shell hiện có sao lưu file khởi động bên cạnh file gốc, cài theme vào `~/.local/share/kali-crimson` và dừng nếu file theme đã bị chỉnh sửa. Dùng `--zshrc '/duong/dan/tuy chon/.zshrc'` cho cả hai lệnh nếu cần; mặc định hỗ trợ `ZDOTDIR`. Sao lưu và bỏ block Crimson thủ công cũ trước khi chuyển sang installer. Kết nối SSH lại để thấy banner.

Gỡ fragment Windows bằng lệnh riêng:

```powershell
./scripts/uninstall-windows.ps1
```

Nếu Terminal giữ các tùy chỉnh profile riêng, quản lý chúng trong Settings. Xem [tài liệu JSON fragment](https://learn.microsoft.com/en-us/windows/terminal/json-fragment-extensions).

## Kali Linux Native Edition

Môi trường tham chiếu: Kali Rolling, XFCE 4.20, QTerminal 2.4.0, QTermWidget 6 và Zsh. Native dùng bảng màu **Kali-Crimson**, nền `#0D0D0D`, JetBrainsMono Nerd Font Mono cỡ 11, độ trong suốt 5% và lề 12px. Không cài ảnh nền terminal; hình nền desktop có thể hiện qua lớp trong suốt.

![Kali Native Edition; đã che dòng mạng](screenshots/kali-native-preview.png)

### Yêu cầu và cài đặt

Chạy bằng tài khoản desktop thường, không chạy toàn bộ script bằng root hoặc sudo. Đóng **tất cả cửa sổ QTerminal**, dùng terminal khác hoặc TTY để tránh QTerminal ghi đè cấu hình khi thoát.

```bash
sudo apt update
sudo apt install python3 zsh fastfetch qterminal fontconfig curl unzip procps
git clone https://github.com/Vali11019/kali-crimson
cd kali-crimson
bash scripts/install-linux.sh
```

Nếu đã có repo, dùng bản hiện tại thay vì clone lại. Script kiểm tra dependency và thư mục dữ liệu QTermWidget 6, tải font Mono còn thiếu từ bản Nerd Fonts v3.4.0 cố định trên GitHub vào thư mục font người dùng rồi làm mới cache. Chỉ cần Internet khi thiếu font. Script cài bảng màu vào `$XDG_DATA_HOME/qterminal/color-schemes` (mặc định `~/.local/share`) và gộp tám thiết lập giao diện trong file mẫu vào cấu hình QTerminal. Không cài desktop hay dịch vụ nền, không sửa file hệ thống; chỉ các lệnh cài gói nêu trên cần sudo.

Prompt và Fastfetch nằm ở `~/.local/share/kali-crimson`. Script thêm đúng một block source có đánh dấu vào `.zshrc`, giữ nội dung khác. Hỗ trợ `ZDOTDIR` và `--zshrc '/duong/dan co khoang trang/.zshrc'`. QTerminal dùng `$XDG_CONFIG_HOME/qterminal.org/qterminal.ini` (mặc định `~/.config`). Các biến XDG phải là đường dẫn tuyệt đối; dùng cùng môi trường khi gỡ. Script từ chối đường dẫn được quản lý qua symlink.

Bản sao lưu riêng tư nằm tại `$XDG_STATE_HOME/kali-crimson/native.json` (mặc định `~/.local/state`). Journal lưu nội dung gốc và giá trị đã cài trước khi sửa, cho phép chạy lại sau gián đoạn và không ghi đè backup khi cài lại. Giữ journal cho đến khi gỡ xong. Nếu đang dùng helper shell, gỡ bằng helper trước khi chuyển sang Native; không dùng hai installer để quản lý cùng theme.

Mở QTerminal và chạy `zsh`. Muốn đặt Zsh làm login shell, chạy `chsh -s "$(command -v zsh)"`, đăng xuất rồi đăng nhập lại. Script không tự đổi login shell. Bật compositor của XFCE để có độ trong suốt.

### Gỡ cài đặt

Đóng QTerminal, dùng cùng tài khoản và các biến XDG lúc cài:

```bash
bash scripts/uninstall-linux.sh
```

File còn nguyên như bản cài sẽ được phục hồi từ backup. Nếu đã sửa sau khi cài, script chỉ phục hồi các khóa Crimson chưa thay đổi và xóa đúng block Zsh của nó, giữ các chỉnh sửa khác. File theme đã chỉnh sửa được giữ lại để kiểm tra. Khi có xung đột, backup được giữ; chạy gỡ nhiều lần vẫn an toàn. Thiếu backup thì thông báo và không đoán để xóa. Không gỡ font hay dependency, kể cả font do script tải; có thể còn thư mục rỗng.

Nếu backup còn lại chặn lần cài mới, đối chiếu bản gốc trong journal với file hiện tại, xử lý file được quản lý đã chỉnh sửa, rồi lưu trữ journal ra ngoài vị trí đang dùng trước khi cài mới. Không xóa backup trước khi lấy lại dữ liệu cần thiết.

## Tính năng

- Crimson Ghost xác định loại phiên khi Zsh khởi động và hiển thị đúng cả khi tắt `PROMPT_SUBST`.
- Màu Crimson, logo Kali tích hợp của Fastfetch, một banner cho mỗi môi trường shell kế thừa.
- Cài theo tài khoản người dùng, block Zsh có đánh dấu và phục hồi thận trọng.
- Fragment Windows độc lập với thiết lập QTerminal Native.

## Khắc phục sự cố và giới hạn tương thích

- **Lỗi ký tự:** chọn đúng tên font của từng phiên bản, chạy `fc-cache -f` trên Linux rồi mở lại terminal.
- **Cấu hình mất sau khi cài:** đóng toàn bộ QTerminal trước khi cài/gỡ để tránh trạng thái trong bộ nhớ ghi đè file.
- **Prompt bị thay hoặc banner lặp:** kiểm tra plugin prompt chạy sau Crimson và các lệnh Fastfetch/Crimson thủ công cũ trong `.zshrc`. Giữ một block source. Shell con kế thừa biến chặn banner; mở terminal mới để xem lại.
- **Không trong suốt:** bật compositor XFCE; driver, môi trường đồ họa và cấu hình compositor có thể ảnh hưởng kết quả.
- **Không thấy thư mục scheme:** installer chỉ nhắm QTermWidget 6. QTermWidget 5, bản build khác, gói sandbox, terminal khác và desktop khác cần chỉnh thủ công; không tự chuyển sang thư mục Qt cũ.
- **Thiếu backup hoặc file bị sửa:** giữ journal để xử lý thủ công; không dùng lệnh xóa diện rộng. Đóng QTerminal trước khi phục hồi backup.
- **Fastfetch báo lỗi:** dùng gói Kali Rolling mới; module có thể khác trên distro khác. NETWORK hiển thị địa chỉ thật; che địa chỉ mạng và thông tin nhận diện trước khi chia sẻ ảnh.

Để nâng cấp bản đã cài, chạy lại lệnh cài đặt của phiên bản đang dùng. Installer nhận diện prompt cũ đi kèm và bảo vệ các file đã sửa. Bản Native giữ thiết lập gốc trong journal phục hồi.

Xem [VALIDATION.md](VALIDATION.md) để biết các bài kiểm tra đã chạy và các bước VMware còn lại. Windows cần PowerShell 7 và Windows Terminal hỗ trợ JSON fragment. Prompt cần Zsh. Prompt root có tác dụng khi root chủ động source theme; installer không sửa cấu hình root.

## Cấu trúc repo

```text
kali/
  crimson.zsh
  fastfetch/crimson.jsonc
  qterminal/Kali-Crimson.colorscheme
  qterminal/qterminal.ini
scripts/
  kali-crimson.py
  install-windows.ps1
  uninstall-windows.ps1
  install-linux.sh
  uninstall-linux.sh
screenshots/
  terminal-preview.png
  kali-native-preview.png
windows/
  color-scheme.json
  profile.json
```

Các bản xuất VM và archive tạm được giữ cục bộ nhưng bị Git bỏ qua, không dùng cho bản phát hành. Cấu hình phân phối chính thức nằm trong `kali/`.

## Giấy phép và ghi nhận

[MIT](LICENSE) áp dụng cho mã, cấu hình và tài liệu tự viết. [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) và [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) có giấy phép riêng (JetBrains Mono: SIL Open Font License 1.1); font được tải riêng ngoài repo. [Fastfetch](https://github.com/fastfetch-cli/fastfetch) cung cấp logo Kali tích hợp. [QTerminal](https://github.com/lxqt/qterminal) và [QTermWidget](https://github.com/lxqt/qtermwidget) là dependency có giấy phép riêng. Tên và logo Kali thuộc chủ sở hữu tương ứng. PNG Windows được cung cấp riêng; MIT không áp dụng cho hình minh họa trong ảnh xem trước hay wallpaper desktop Native.
