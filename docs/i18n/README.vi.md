# Touhou Trainer

Trainer desktop Windows dành cho 13 trò chơi chính trong loạt Touhou
Project. Chương trình đọc và chỉnh sửa trực tiếp bộ nhớ của trò chơi đang
chạy, đồng thời cung cấp các hệ số tùy chọn khi chạy cho sát thương, tốc độ
di chuyển và tốc độ bắn. Chương trình không sửa đổi tệp trò chơi và không chứa
dữ liệu trò chơi.

![Interface screenshot](../images/screenshots/screenshot.vi.png)

## Trò chơi được hỗ trợ

| ID | Tên chính thức bằng tiếng Anh |
|---|---|
| TH20 | Fossilized Wonders |
| TH18 | Unconnected Marketeers |
| TH17 | Wily Beast and Weakest Creature |
| TH16 | Hidden Star in Four Seasons |
| TH15 | Legacy of Lunatic Kingdom |
| TH14 | Double Dealing Character |
| TH13 | Ten Desires |
| TH12 | Undefined Fantastic Object |
| TH11 | Subterranean Animism |
| TH10 | Mountain of Faith |
| TH08 | Imperishable Night |
| TH07 | Perfect Cherry Blossom |
| TH06 | The Embodiment of Scarlet Devil |

## Tính năng

- Đọc, đặt và khóa Sức mạnh, Mạng, Thẻ phép (bom) hiện tại và, nếu trò chơi có
  cung cấp, Điểm.
- Hệ số sát thương khi chạy (0.10–100.00×), hệ số tốc độ di chuyển của người
  chơi (0.10–10.00×) và hệ số tốc độ bắn áp dụng cho cả đạn chính lẫn tùy chọn
  (0.10–10.00×).
- Các bản vá chỉ được áp dụng cho tiến trình đang chạy và được khôi phục khi
  tắt hệ số hoặc thoát trainer.
- Tự động xác thực phiên bản của tệp thực thi trò chơi đã chọn.
- 18 ngôn ngữ giao diện và danh sách ngôn ngữ có thể cuộn.
- Nhận biết DPI của hệ thống với khả năng tự động điều chỉnh cỡ chữ Tk.

## Ngôn ngữ giao diện

简体中文, 繁體中文, 日本語, English, 한국어, العربية, Français, Deutsch, Español,
Русский, Italiano, Bahasa Indonesia, Tiếng Việt, Português (Brasil), ไทย, Polski,
Nederlands, Türkçe.

Xem [chỉ mục ngôn ngữ](README.md) để có liên kết đến mọi README đã bản địa hóa.

## Yêu cầu

- Windows 10 hoặc 11, 64-bit.
- Python 3.10 trở lên (khuyến nghị Python 3.12) với `tkinter` thuộc thư viện
  chuẩn.
- PyInstaller chỉ cần thiết để tạo tệp thực thi di động. Tập lệnh build sẽ cài đặt
  PyInstaller vào một môi trường ảo tạm thời nếu chưa có.
- Một tệp thực thi tương ứng của phiên bản trò chơi được hỗ trợ phải đang chạy.

## Chạy từ mã nguồn

Chạy từ thư mục gốc của dự án:

```powershell
cd th20_trainer
python th20_trainer.py
python th20_trainer.py --lang en --game th20
```

`--game` chấp nhận các ID được liệt kê ở trên. `--lang` chấp nhận các mã ngôn
ngữ giao diện được dùng trong các tệp locale (ví dụ `en`, `de`, `pt-BR`,
`zh-Hans`). Trainer cũng có thể được khởi chạy bằng `START.bat`.

## Xây dựng bản phát hành di động

Chạy từ thư mục gốc của dự án:

```powershell
python th20_trainer\build_release.py
```

Tập lệnh xác thực tất cả tệp locale, tạo tệp thực thi một tệp bằng PyInstaller,
cập nhật SHA-256 trong `release/使用说明.txt` và tạo
`release/TouhouTrainer-portable-win64.zip`. Các tệp JSON được bản địa hóa được
nhúng trong tệp thực thi. `release/使用说明.txt` phải tồn tại; tệp này được đính
kèm trong cây mã nguồn này, còn exe và zip được tạo thì cố ý không được commit.

## Bố cục dự án

```text
Touhou Trainer/
├─ th20_trainer/
│  ├─ th20_trainer.py       # GUI, backend bộ nhớ và các bản vá runtime
│  ├─ i18n.py               # tải ngôn ngữ, bí danh và dự phòng
│  ├─ build_release.py      # trình tạo bản phát hành
│  ├─ README.md             # hướng dẫn kỹ thuật đầy đủ (tiếng Trung)
│  ├─ START.bat
│  ├─ assets/
│  └─ locales/              # 18 danh mục JSON
├─ release/使用说明.txt      # hướng dẫn người dùng cuối và tệp giữ chỗ/cập nhật hash
├─ docs/
│  ├─ AI_HANDOFF.md         # ghi chú tiếp tục chi tiết cho tác nhân AI
│  ├─ images/
│  └─ i18n/                 # các tệp README đã bản địa hóa
├─ AGENTS.md                # quy tắc ngắn gọn để tác nhân AI bắt đầu
├─ README.md                # lối vào chính của dự án
└─ .gitignore
```

## Tài liệu

- [Hướng dẫn kỹ thuật đầy đủ (tiếng Trung)](../../th20_trainer/README.md)
- [Ghi chú tiếp tục cho AI](../AI_HANDOFF.md)
- [Chỉ mục ngôn ngữ](README.md)
- [Lối vào chính của dự án](../../README.md)

## Ghi chú và giới hạn

- Chỉ sử dụng trainer với các trò chơi bạn sở hữu hợp pháp. Tệp thực thi, tệp dữ
  liệu và tài nguyên của trò chơi không được bao gồm trong kho lưu trữ này.
- Trainer chỉ thay đổi bộ nhớ của tiến trình. Đóng trainer hoặc khởi động lại
  trò chơi sẽ khôi phục các giá trị và byte mã gốc.
- Một số mục dùng chung một mutex đơn thực thể (TH12, TH13 và TH14); chỉ chạy
  một trong số chúng tại một thời điểm.
- Nếu thay đổi tỉ lệ hiển thị của Windows khi trainer đang chạy, cửa sổ có thể
  trông kém rõ nét trong thời gian ngắn cho đến khi khởi động lại trainer. Các
  thay đổi tỉ lệ trên nhiều màn hình không được Per-Monitor V2 xử lý trong phiên
  bản này.
- Văn bản tiếng Ả Rập được dịch và hiển thị đầy đủ, nhưng bố cục giao diện tổng
  thể vẫn theo hướng từ trái sang phải.
