#!/usr/bin/env python3
"""Theo dõi chỉ đạo: việc quá hạn, sắp hạn, tỷ lệ đúng hạn theo đơn vị.

python chi_dao.py chi_dao.csv --ngay 2027-01-11 -o chi_dao.xlsx
Cột: ma, noi_dung, don_vi, nguoi, han, trang_thai (chua/dang/xong/dung). han = hạn đang áp dụng, sau gia hạn nếu có
     (tùy chọn: ngay_giao, ngay_xong, so_lan_gia_han, han_goc)
Việc đã xong được chấm đúng hạn hay trễ theo han_goc nếu có; đã gia hạn thì phải ghi han_goc, nếu không tỷ lệ đúng hạn sẽ đẹp hơn thật.
"""
import argparse
import datetime as dt

from openpyxl import Workbook

from xlsx_chung import (NEN_CANH_BAO, NEN_NHAP, LoiDuLieu, an_toan, chay, chu, chuan_hoa, doc_bang, ghi_canh_bao, ghi_hang,
                        hang_tieu_de, luu, ngay, so, tieu_de, trang_in)

TEN = {"chua": "Chưa làm", "dang": "Đang làm", "xong": "Xong", "dung": "Dừng"}


def tinh_trang(tt, han, moc, xong=None, sap=3):
    """-> (nhãn, số ngày trễ)."""
    if han is None:
        return ("Xong đúng hạn" if tt == "xong" else "Dừng" if tt == "dung" else "CHƯA CÓ HẠN"), 0
    if tt == "dung":
        return "Dừng", 0
    if tt == "xong":
        if xong is None:
            return "Xong, thiếu ngày", 0
        return ("Xong trễ", (xong - han).days) if xong > han else ("Xong đúng hạn", 0)
    if moc > han:
        return "QUÁ HẠN", (moc - han).days
    return ("Sắp đến hạn" if (han - moc).days <= sap else "Trong hạn"), 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bang")
    p.add_argument("--ngay", default=dt.date.today().isoformat())
    p.add_argument("--sap-han", type=int, default=3, help="số ngày coi là sắp đến hạn")
    p.add_argument("-o", "--ra", default="chi_dao.xlsx")
    a = p.parse_args()
    moc, ds, cb = ngay(a.ngay), [], []
    for d in doc_bang(a.bang, ["ma", "noi_dung", "don_vi", "nguoi", "han", "trang_thai"]):
        tt = chuan_hoa(d["trang_thai"])
        if tt not in TEN:
            raise LoiDuLieu(f"Dòng {d['_hang']}: trang_thai phải là chua, dang, xong hoặc dung")
        ma = chu(d, "ma")
        if not chu(d, "han"):
            cb.append(f"{ma}: chưa có hạn; chốt hạn hoặc hủy chính thức")
        if not chu(d, "nguoi"):
            cb.append(f"{ma}: chưa có người chịu trách nhiệm")
        han = ngay(d["han"], f"Dòng {d['_hang']}") if chu(d, "han") else None
        goc = ngay(d["han_goc"]) if chu(d, "han_goc") else None
        xong = ngay(d["ngay_xong"]) if chu(d, "ngay_xong") else None
        nhan, tre = tinh_trang(tt, goc if tt == "xong" and goc else han, moc, xong, a.sap_han)
        gh = int(so(d, "so_lan_gia_han", 0.0))
        if gh and not goc:
            cb.append(f"{ma}: có gia hạn nhưng thiếu han_goc, đang chấm theo hạn mới")
        if gh >= 2 and tt in ("chua", "dang"):
            cb.append(f"{ma}: đã gia hạn {gh} lần")
        ds.append((ma, chu(d, "noi_dung"), chu(d, "don_vi"), chu(d, "nguoi"), han, TEN[tt], nhan, tre, gh, (moc - goc).days if goc and tt in ("chua", "dang") and moc > goc else (xong - goc).days if goc and tt == "xong" and xong and xong > goc else None, goc, xong))
    thu_tu = ["QUÁ HẠN", "CHƯA CÓ HẠN", "Sắp đến hạn", "Trong hạn", "Xong, thiếu ngày", "Xong trễ", "Xong đúng hạn", "Dừng"]
    ds.sort(key=lambda x: (thu_tu.index(x[6]), -x[7], x[4] or dt.date.max))

    wb = Workbook()
    ws = wb.active
    ws.title = "Chỉ đạo"
    tieu_de(ws, f"THEO DÕI CHỈ ĐẠO ĐẾN {moc:%d/%m/%Y}", 12)
    hang_tieu_de(ws, 3, ["Mã", "Nội dung", "Đơn vị", "Người phụ trách", "Hạn", "Trạng thái", "Đánh giá", "Trễ (ngày)", "Lần gia hạn", "Trễ so hạn gốc", "Hạn gốc", "Ngày xong"],
                 [10, 52, 18, 22, 12, 12, 16, 9, 9, 11, 12, 12])
    for i, x in enumerate(ds, 4):
        ghi_hang(ws, i, [an_toan(v) for v in x], {5: "dd/mm/yyyy", 11: "dd/mm/yyyy", 12: "dd/mm/yyyy"},
                 nen=NEN_CANH_BAO if x[6] in ("QUÁ HẠN", "CHƯA CÓ HẠN") else NEN_NHAP if x[6] == "Sắp đến hạn" else None)
    dv = wb.create_sheet("Theo đơn vị")
    hang_tieu_de(dv, 1, ["Đơn vị", "Tổng", "Đang mở", "Quá hạn", "Xong đúng hạn", "Xong trễ", "Tỷ lệ đúng hạn"], [28, 9, 10, 10, 15, 10, 15])
    print(f"Đã ghi {a.ra}: {len(ds)} chỉ đạo")
    for i, t in enumerate(sorted({x[2] for x in ds}), 2):
        n = [x[6] for x in ds if x[2] == t]
        ghi_hang(dv, i, [an_toan(t), len(n), sum(v in thu_tu[:4] for v in n), n.count("QUÁ HẠN"), n.count("Xong đúng hạn"),
                         n.count("Xong trễ"), f'=IF(D{i}+E{i}+F{i}=0,"",E{i}/(D{i}+E{i}+F{i}))'], {7: "0%"})
        print(f"  {t}: {len(n)} việc, quá hạn {n.count('QUÁ HẠN')}, xong đúng hạn {n.count('Xong đúng hạn')}, xong trễ {n.count('Xong trễ')}")
    n, c = [x[6] for x in ds], 1 + len({x[2] for x in ds})
    if n:
        ghi_hang(dv, c + 1, ["TOÀN CÔNG TY"] + [f"=SUM({x}2:{x}{c})" for x in "BCDEF"] + [f'=IF(D{c + 1}+E{c + 1}+F{c + 1}=0,"",E{c + 1}/(D{c + 1}+E{c + 1}+F{c + 1}))'], {7: "0%"}, dam=True)
        m, d_ = n.count("Xong đúng hạn"), n.count("QUÁ HẠN") + n.count("Xong đúng hạn") + n.count("Xong trễ")
        print(f"  TOÀN CÔNG TY: {len(n)} việc, quá hạn {n.count('QUÁ HẠN')}, xong đúng hạn {m}, xong trễ {n.count('Xong trễ')}" + (f", tỷ lệ đúng hạn {m / d_:.0%}" if d_ else ""))
    ghi_canh_bao(ws, 5 + len(ds), cb, 2)
    ng = wb.create_sheet("Theo người")
    hang_tieu_de(ng, 1, ["Người", "Tổng", "Đang giữ", "Quá hạn", "Trễ nhiều nhất (ngày)", "Xong đúng hạn", "Xong trễ"], [28, 9, 10, 10, 14, 15, 10])
    for i, t in enumerate(sorted({x[3] for x in ds}), 2):
        v = [x for x in ds if x[3] == t]
        n = [x[6] for x in v]
        ghi_hang(ng, i, [an_toan(t or "(chưa giao ai)"), len(n), sum(y in thu_tu[:4] for y in n), n.count("QUÁ HẠN"), max(x[7] for x in v if x[6] == "QUÁ HẠN") if "QUÁ HẠN" in n else None,
                         n.count("Xong đúng hạn"), n.count("Xong trễ")])
    ng.cell(3 + len({x[3] for x in ds}), 1, "Dùng để tìm chỗ vướng. Ít việc thì không so người với người; hỏi lý do trễ trước khi đánh giá.")
    trang_in(ng, ngang=False)
    trang_in(ws)
    trang_in(dv, ngang=False)
    luu(wb, a.ra)
    for x in ds:
        if x[6] == "QUÁ HẠN":
            print(f"  QUÁ HẠN {x[7]} ngày: {x[0]} {x[1]} ({x[3] or 'chưa có người'})")


if __name__ == "__main__":
    chay(main)
