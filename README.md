# Client-Centric Session Proxy Simulator

## Thông tin sinh viên

- Họ và tên: Nguyễn Trung Hiếu
- MSSV: N23DCCN088

## Mục tiêu

Mô phỏng proxy giữa client và ba replica. Proxy duy trì `V_read` và `V_write`, chặn replica không đáp ứng monotonic reads, và lấy write set còn thiếu để đáp ứng read-your-writes.

## Công nghệ

- Python 3.10 trở lên
- Thư viện chuẩn Python

## Cài đặt

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Chạy

```powershell
python session_proxy.py
```

## Kiểm thử

```powershell
python -m pytest -q
```
