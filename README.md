<p align="center">
  <img src="docs/provpn-logo.png" alt="PROVPN" width="160">
</p>

<h1 align="center">PROVPN</h1>

<p align="center">
  <strong>VPN → Local SOCKS5 &amp; HTTP Proxy Pool</strong>
</p>

<p align="center">
  <img alt="Version" src="https://img.shields.io/badge/Version-2.0.0-10b981">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-38bdf8">
  <img alt="Platform" src="https://img.shields.io/badge/Platform-Windows-0078D6">
  <img alt="UI" src="https://img.shields.io/badge/UI-PyQt5-41CD52">
  <img alt="Docker" src="https://img.shields.io/badge/Docker-OpenVPN%20%2B%20Kill--Switch-2496ED">
</p>

**PROVPN** là ứng dụng desktop (PyQt5) kèm Local HTTP API (FastAPI), biến tài khoản **OpenVPN** (NordVPN / Surfshark / PIA / ExpressVPN hoặc file `.ovpn` tùy chỉnh) thành nhiều **SOCKS5 & HTTP proxy độc lập** chạy trong các container Docker tách biệt — mỗi proxy một IP riêng, tích hợp **VPN Kill-Switch** chống rò rỉ IP thật.

---

## Điểm nổi bật trên PROVPN v2.0

- **Giao diện PROVPN Obsidian mới**: Dark UI nền tối hiện đại với điểm nhấn Emerald / Cyan, dễ nhìn khi chạy hàng chục proxy.
- **SOCKS5 + HTTP song song**: Mỗi container tự mở cả **SOCKS5** (`microsocks`, port `30001+`) và **HTTP** (`tinyproxy`, port `40001+` = SOCKS5 + 10000).
- **VPN Kill-Switch bằng `iptables`**: Tự động chặn toàn bộ lưu lượng ra ngoài nếu kết nối OpenVPN bị rớt, kèm watchdog giám sát tiến trình OpenVPN & giao diện `tun0`.
- **Khóa mạng LAN chuẩn xác**: Khi tắt `Allow LAN` (mặc định tắt để an toàn), Docker chỉ bind cổng ở `127.0.0.1` và xuất URL dùng `127.0.0.1`.
- **Tìm kiếm & lọc bảng realtime**: Lọc nhanh theo từ khóa (port, IP, quốc gia, nhà máy, nhà cung cấp), trạng thái và nhà cung cấp VPN.
- **Xuất danh sách Proxy hàng loạt**: Hộp thoại xuất theo phạm vi (*Đang chọn / Đang chạy / Đang hiển thị / Tất cả*), chọn giao thức **SOCKS5 / HTTP**, chọn định dạng (**GPM / Antidetect**, **URL chuẩn**, hoặc **Thuần `host:port:user:pass`**), copy Clipboard hoặc lưu `.txt`.
- **Nhận file `.ovpn` linh hoạt**: Tự quét file `.ovpn` dù bạn đặt thẳng trong `nordvpn_ovpn/`, `pia_ovpn/` hay trong thư mục con `ovpn_udp/`.
- **Build Docker Image 1 chạm (không kèm file `.tar` nặng trong Git)**: Trình hướng dẫn lần đầu tự động build image `provpn-proxy:latest` từ `docker/vpn-proxy/Dockerfile` (hoặc nạp file `.tar` offline nếu bạn đặt trong `bundle/`).
- **Local REST API + Swagger**: Tự động mở API trên `http://127.0.0.1:8765` (tùy chọn bảo vệ bằng `X-API-Key`) để điều khiển từ tool/script tự động.

---

## Yêu cầu hệ thống

- Windows 10/11 (khuyến nghị bật ảo hóa VT-x / AMD-V và WSL2)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) đang chạy (**Engine running**)
- Python 3.10+
- Tài khoản VPN có **OpenVPN Manual / Service Credentials** + file cấu hình `.ovpn` (UDP)

---

## Cài đặt & chạy nhanh (Windows)

```bat
git clone https://github.com/pr0vjp/PROVPN.git
cd PROVPN
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
run_desktop.bat
```

Hoặc chạy trực tiếp:

```bat
python PROVPN.py
```

Lần đầu mở app, bảng **Chuẩn bị môi trường** sẽ kiểm tra WSL / Docker Desktop và cung cấp nút **Build / Nạp image** để tự tạo image `provpn-proxy:latest` (bạn cũng có thể build tay bằng lệnh):

```bat
docker build -t provpn-proxy:latest .\docker\vpn-proxy
```

---

## Lấy Credentials & file `.ovpn`

> **Lưu ý**: Không dùng email/mật khẩu đăng nhập app VPN. Hãy dùng **Manual / Service Credentials** (username/password dành riêng cho OpenVPN).

| Nhà cung cấp | Nơi lấy OpenVPN Credentials & file `.ovpn` | Thư mục đặt file `.ovpn` |
|---|---|---|
| **NordVPN** | [Manual configuration](https://my.nordaccount.com/dashboard/nordvpn/manual-configuration/) | `nordvpn_ovpn/` *(hoặc `nordvpn_ovpn/ovpn_udp/`)* |
| **Surfshark** | [OpenVPN manual setup](https://my.surfshark.com/vpn/manual-setup/main/openvpn) | `surfshark_ovpn/` |
| **ExpressVPN** | [Manual setup](https://portal.expressvpn.com/setup#manual) | `expressvpn_ovpn/` |
| **PIA** | Dashboard tài khoản PIA → OpenVPN config | `pia_ovpn/` *(hoặc `pia_ovpn/ovpn_udp/`)* |

- Ứng dụng **không kèm sẵn** file `.ovpn`. Tạo thư mục tương ứng cạnh `PROVPN.py` rồi chép file `.ovpn` (ưu tiên UDP) vào, hoặc dùng nút **Import .ovpn** trên thanh bên.
- Có thể nhập credentials trực tiếp trên giao diện, trong mục **Cài đặt**, hoặc copy `.env.example` thành `.env`.

---

## Sử dụng Proxy sau khi Bật

Mặc định (khi `ALLOW_LAN=false`):

```text
SOCKS5: socks5://proxyuser:proxypass@127.0.0.1:30001
HTTP:   http://proxyuser:proxypass@127.0.0.1:40001
```

Khi bật `Allow LAN`, thay `127.0.0.1` bằng IP LAN của máy bạn (nhớ đổi `DEFAULT_PROXY_USER` / `DEFAULT_PROXY_PASS` trước khi chia sẻ LAN).

Kiểm tra nhanh bằng `curl`:

```bat
curl --proxy socks5://proxyuser:proxypass@127.0.0.1:30001 https://api.ipify.org
curl --proxy http://proxyuser:proxypass@127.0.0.1:40001 https://api.ipify.org
```

---

## Cấu trúc thư mục

```text
PROVPN/
├── PROVPN.py              # Entry point khởi chạy ứng dụng
├── run_desktop.bat        # Launcher nhanh cho Windows (tự nhận .venv)
├── desktop/               # Giao diện PyQt5 (PROVPN Obsidian, bộ lọc, xuất proxy, setup wizard)
├── backend/               # Core logic, SQLite, Docker manager, Local FastAPI
├── docker/vpn-proxy/      # Dockerfile & entrypoint.sh (OpenVPN + Kill-Switch + microsocks + tinyproxy)
├── bundle/                # (Tùy chọn) đặt file .tar để nạp image offline
├── tests/                 # Unit tests kiểm thử backend, catalog, export, Kill-Switch
├── docs/                  # Logo & tài liệu
└── .env.example           # Mẫu cấu hình môi trường
```

---

## Local API (tùy chọn)

Khi PROVPN đang chạy, Local API tự động khởi chạy tại `http://127.0.0.1:8765` (có thể đổi cổng trong mục **Tài liệu API**):

- Swagger UI: `http://127.0.0.1:8765/docs`
- Health check: `GET /health`
- Nếu đã cấu hình `API_KEY` trong **Cài đặt** / `.env`, gửi kèm header `X-API-Key`.

---

## Tải bản `.exe` hoặc tự build Windows Executable

- **Tải trực tiếp**: Vào mục **[Releases](https://github.com/pr0vjp/PROVPN/releases)** để tải `PROVPN.exe` (chạy độc lập, không cần cài Python).
- **Tự build từ mã nguồn**: Chạy lệnh sau tại thư mục gốc dự án để tạo `dist\PROVPN.exe`:

```bat
build_exe.bat
```

---

## Kiểm thử (Tests)

```bat
python -m unittest discover -s tests -v
```
