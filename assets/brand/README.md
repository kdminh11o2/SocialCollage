# Logo

Đặt logo PNG **nền trong suốt** vào thư mục này, ví dụ `logo.png`, rồi thêm vào kịch bản:

```json
"style": {"logo": {"file": "brand/logo.png", "corner": "top-right", "width": 0.18, "margin": 0.03}}
```

- `corner`: `top-left` (mặc định), `top-right`, `bottom-left`, `bottom-right`.
- `width`: bề ngang logo so với bề ngang ảnh. `margin`: khoảng cách tới mép.
- `make` cảnh báo nếu logo che mặt. Chữ thường nằm dưới mỗi khung, nên hai góc trên an toàn hơn.

File trong thư mục này (trừ README) không bị đưa lên GitHub.
