# Skill Ban Trợ lý, Thư ký

7 người, 7 chức danh. Mỗi vị trí có skill phụ trách, cộng một skill ghi góp ý.

| Vị trí | Skill | Công cụ Excel |
|---|---|---|
| Trợ lý Ban Giám đốc | `thienan-tro-ly-ban-giam-doc` | chi_dao |
| Thư ký Ban Giám đốc | `thienan-thu-ky-ban-giam-doc` |  |
| Nhân viên quản lý sản xuất | `thienan-quan-ly-san-xuat` | danh_muc |
| Trợ lý Chiến lược và Kế hoạch | `thienan-tro-ly-chien-luoc-ke-hoach` | ngan_sach |
| Trợ lý Quản trị hệ thống | `thienan-tro-ly-quan-tri-he-thong` |  |
| Trợ lý Công nghệ thông tin | `thienan-tro-ly-cntt` |  |
| Trợ lý Quản lý kế hoạch | `thienan-tro-ly-quan-ly-ke-hoach` | chi_dao |
| Cả phòng | `thienan-gop-y-tro-ly-thu-ky` | |

> Phần việc từng vị trí đang suy từ tên chức danh và thông lệ ngành. Người phụ trách phòng cần duyệt và điền `shared/quy-dinh-phong.md` trước khi dùng rộng. Căn cứ pháp lý rà ngày 29/12/2026, chưa đối chiếu bản ký số.

## Cài đặt

Ứng dụng Claude: **Plugin › Thêm › Thêm marketplace**, nhập `sondev01/thienan-tro-ly-thu-ky`.

Claude Code:

```
/plugin marketplace add sondev01/thienan-tro-ly-thu-ky
/plugin install thienan-tro-ly-thu-ky@thienan-tro-ly-thu-ky
```

## Skill tốt lên như thế nào

1. Nhân viên sửa câu trả lời, skill góp ý tạo ra một dòng chuẩn.
2. Người giữ sổ dán dòng đó vào `gop-y/so-gop-y.csv`.
3. Mỗi tuần chạy `python tools/tong_hop_gop_y.py` để gom các góp ý trùng nhau.
4. Người phụ trách duyệt hoặc từ chối, ghi vào cột `trang_thai`, `nguoi_duyet`.
5. Sửa skill hoặc `shared/quy-dinh-phong.md`, chạy lại `kiem-thu/tinh-huong.md`.
6. Tăng số phiên bản, ghi `CHANGELOG.md`, đẩy lên GitHub.

Skill không tự thay đổi khi chưa duyệt.

## Sửa repo

`shared/` là bản gốc. Sửa xong chạy:

```
python tools/dong_bo.py && python tools/kiem_tra.py && python -m unittest discover tests
```

Repo để riêng tư. Không đưa giá mua, tên người, số tài khoản lên đây.
