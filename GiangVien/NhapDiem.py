import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem
from PyQt6.QtCore import Qt
from database import Database


class NhapDiem(QtWidgets.QMainWindow):

    # ================================================================
    # 1. KHỞI TẠO GIAO DIỆN NHẬP ĐIỂM
    # ================================================================
    def __init__(self, ma_gv, trang_chu_window=None):
        super().__init__()

        # --- Tải file UI ---
        try:
            ui_path = os.path.join(os.path.dirname(__file__), "..", "GUI_GiangVien", "NhapDiem.ui")
            uic.loadUi(ui_path, self)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể tải NhapDiem.ui: {str(e)}")
            return

        # --- Lưu thông tin hệ thống ---
        self.ma_gv = ma_gv
        self.db = Database()
        self.trang_chu_window = trang_chu_window

        # --- Khởi tạo giao diện ---
        self.thiet_lap_ket_noi()
        self.tai_lop_hoc()
        self.tai_mon_hoc()

    # ================================================================
    # 2. THIẾT LẬP KẾT NỐI CÁC NÚT – COMBOBOX – SỰ KIỆN
    # ================================================================
    def thiet_lap_ket_noi(self):
        try:
            self.cbbLop.currentTextChanged.connect(self.cap_nhat_danh_sach_sinh_vien)
            self.cbbMonHoc.currentTextChanged.connect(self.cap_nhat_danh_sach_sinh_vien)

            self.btnThem.clicked.connect(self.them_diem)
            self.btnSua.clicked.connect(self.sua_diem)
            self.btnXoa.clicked.connect(self.xoa_diem)
            self.btnThoat.clicked.connect(self.tro_ve_trang_giangvien)

            self.dgvDSDIEM.itemSelectionChanged.connect(self.tai_du_lieu_hang_chon)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi thiết lập kết nối: {str(e)}")

    # ================================================================
    # 3. TRỞ VỀ TRANG CHỦ GIẢNG VIÊN
    # ================================================================
    def tro_ve_trang_giangvien(self):
        """Quay về trang chủ giảng viên"""
        self.trang_chu_window.show()
        self.close()

    # ================================================================
    # 4. TẢI DANH SÁCH LỚP GIẢNG VIÊN ĐƯỢC PHÂN CÔNG
    # ================================================================
    def tai_lop_hoc(self):
        try:
            truy_van = """
                SELECT DISTINCT MaLop 
                FROM PhanCongGiangDay 
                WHERE MaGV = ?
            """
            cac_lop = self.db.fetch_all(truy_van, (self.ma_gv,))

            if not cac_lop:
                QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Không có lớp học nào được phân công cho bạn")
                return

            self.cbbLop.clear()
            self.cbbLop.addItems([lop[0] for lop in cac_lop])

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách lớp: {str(e)}")

    # ================================================================
    # 5. TẢI DANH SÁCH MÔN GIẢNG VIÊN ĐƯỢC PHÂN CÔNG
    # ================================================================
    def tai_mon_hoc(self):
        try:
            truy_van = """
                SELECT DISTINCT MaMon 
                FROM PhanCongGiangDay 
                WHERE MaGV = ?
            """
            cac_mon = self.db.fetch_all(truy_van, (self.ma_gv,))

            if not cac_mon:
                QtWidgets.QMessageBox.warning(self, "Cảnh báo", "Không có môn học nào được phân công")
                return

            self.cbbMonHoc.clear()
            self.cbbMonHoc.addItems([mon[0] for mon in cac_mon])

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách môn: {str(e)}")

    # ================================================================
    # 6. CẬP NHẬT DANH SÁCH SINH VIÊN + ĐIỂM DƯỚI BẢNG
    # ================================================================
    def cap_nhat_danh_sach_sinh_vien(self):
        ma_lop_chon = self.cbbLop.currentText()
        ma_mon_chon = self.cbbMonHoc.currentText()

        if not ma_lop_chon or not ma_mon_chon:
            return

        try:
            # --- Thiết lập bảng ---
            self.dgvDSDIEM.setColumnCount(8)
            self.dgvDSDIEM.setHorizontalHeaderLabels([
                'Mã Lớp', 'Mã SV', 'Họ Tên', 'Mã Môn',
                'Điểm CC', 'Điểm GK', 'Điểm CK', 'Nhận xét'
            ])

            # --- Truy vấn dữ liệu ---
            truy_van = """
                SELECT sv.MaLop, sv.MaSV, sv.HoTen, dkmh.MaMon, 
                       d.DiemChuyenCan, d.DiemGiuaKy, d.DiemCuoiKy, d.NhanXet
                FROM SinhVien sv
                JOIN DangKyMonHoc dkmh ON sv.MaSV = dkmh.MaSV
                LEFT JOIN Diem d ON sv.MaSV = d.MaSV AND dkmh.MaMon = d.MaMon
                JOIN PhanCongGiangDay pc ON sv.MaLop = pc.MaLop AND dkmh.MaMon = pc.MaMon
                WHERE sv.MaLop = ? AND dkmh.MaMon = ? AND pc.MaGV = ?
            """

            sinh_vien = self.db.fetch_all(truy_van, (ma_lop_chon, ma_mon_chon, self.ma_gv))

            if not sinh_vien:
                self.dgvDSDIEM.setRowCount(0)
                return

            # --- Hiển thị dữ liệu lên bảng ---
            self.dgvDSDIEM.setRowCount(len(sinh_vien))
            for hang, sv in enumerate(sinh_vien):
                for cot, gia_tri in enumerate(sv):
                    muc = QTableWidgetItem(str(gia_tri) if gia_tri else "")
                    muc.setFlags(muc.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.dgvDSDIEM.setItem(hang, cot, muc)

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật danh sách: {str(e)}")

    # ================================================================
    # 7. TẢI DỮ LIỆU TỪ DÒNG ĐƯỢC CHỌN LÊN Ô NHẬP
    # ================================================================
    def tai_du_lieu_hang_chon(self):
        try:
            hang_chon = self.dgvDSDIEM.currentRow()
            if hang_chon >= 0:
                self.txtCC.setText(self.dgvDSDIEM.item(hang_chon, 4).text())
                self.txtGK.setText(self.dgvDSDIEM.item(hang_chon, 5).text())
                self.txtCK.setText(self.dgvDSDIEM.item(hang_chon, 6).text())
                self.txtNX.setText(self.dgvDSDIEM.item(hang_chon, 7).text())
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu hàng: {str(e)}")

    # ================================================================
    # 8. THÊM ĐIỂM CHO SINH VIÊN
    # ================================================================
    def them_diem(self):
        hang_chon = self.dgvDSDIEM.currentRow()
        if hang_chon < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn sinh viên để nhập điểm")
            return

        try:
            # --- Lấy thông tin ---
            ma_sv = self.dgvDSDIEM.item(hang_chon, 1).text()
            ma_mon = self.cbbMonHoc.currentText()

            diem_cc = float(self.txtCC.text())
            diem_gk = float(self.txtGK.text())
            diem_ck = float(self.txtCK.text())
            nhan_xet = self.txtNX.text()

            # --- Kiểm tra điểm hợp lệ ---
            if not (0 <= diem_cc <= 10 and 0 <= diem_gk <= 10 and 0 <= diem_ck <= 10):
                raise ValueError("Điểm phải từ 0 đến 10")

            # --- Tạo mã điểm duy nhất ---
            ma_diem = f"D{ma_sv}{ma_mon}"

            # --- Kiểm tra xem mã điểm đã tồn tại chưa ---
            truy_van_kiem_tra = "SELECT COUNT(*) FROM Diem WHERE MaDiem = ?"
            da_ton_tai = self.db.fetch_one(truy_van_kiem_tra, (ma_diem,))[0]
            if da_ton_tai > 0:
                raise Exception("Mã điểm này đã tồn tại trong cơ sở dữ liệu")

            # --- Lưu vào CSDL ---
            truy_van = """
                INSERT INTO Diem (MaDiem, MaSV, MaMon, MaGV, DiemChuyenCan, 
                                  DiemGiuaKy, DiemCuoiKy, NhanXet)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            if not self.db.execute_query(truy_van, (ma_diem, ma_sv, ma_mon, self.ma_gv,
                                                    diem_cc, diem_gk, diem_ck, nhan_xet)):
                raise Exception("Không thể thêm điểm vào cơ sở dữ liệu")

            self.cap_nhat_danh_sach_sinh_vien()
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã thêm điểm thành công")

        except ValueError as e:
            QtWidgets.QMessageBox.warning(self, "Lỗi", str(e))
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi thêm điểm: {str(e)}")

    # ================================================================
    # 9. SỬA ĐIỂM SINH VIÊN
    # ================================================================
    def sua_diem(self):
        hang_chon = self.dgvDSDIEM.currentRow()
        if hang_chon < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn sinh viên để sửa điểm")
            return

        try:
            ma_sv = self.dgvDSDIEM.item(hang_chon, 1).text()
            ma_mon = self.cbbMonHoc.currentText()

            diem_cc = float(self.txtCC.text())
            diem_gk = float(self.txtGK.text())
            diem_ck = float(self.txtCK.text())
            nhan_xet = self.txtNX.text()

            # --- Kiểm tra hợp lệ ---
            if not (0 <= diem_cc <= 10 and 0 <= diem_gk <= 10 and 0 <= diem_ck <= 10):
                raise ValueError("Điểm phải từ 0 đến 10")

            # --- Update dữ liệu ---
            truy_van = """
                UPDATE Diem 
                SET DiemChuyenCan = ?, DiemGiuaKy = ?, DiemCuoiKy = ?, NhanXet = ?
                WHERE MaSV = ? AND MaMon = ? AND MaGV = ?
            """

            if not self.db.execute_query(truy_van,
                                         (diem_cc, diem_gk, diem_ck, nhan_xet, ma_sv, ma_mon, self.ma_gv)):
                raise Exception("Không thể cập nhật điểm")

            self.cap_nhat_danh_sach_sinh_vien()
            QtWidgets.QMessageBox.information(self, "Thành công", "Đã cập nhật điểm thành công")

        except ValueError as e:
            QtWidgets.QMessageBox.warning(self, "Lỗi", str(e))
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi sửa điểm: {str(e)}")

    # ================================================================
    # 10. XÓA ĐIỂM SINH VIÊN
    # ================================================================
    def xoa_diem(self):
        hang_chon = self.dgvDSDIEM.currentRow()
        if hang_chon < 0:
            QtWidgets.QMessageBox.warning(self, "Lỗi", "Vui lòng chọn sinh viên để xóa điểm")
            return

        try:
            ma_sv = self.dgvDSDIEM.item(hang_chon, 1).text()
            ma_mon = self.cbbMonHoc.currentText()

            # --- Xác nhận trước khi xóa ---
            tra_loi = QtWidgets.QMessageBox.question(
                self, "Xác nhận",
                "Bạn có chắc muốn xóa điểm này không?",
                QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No
            )

            if tra_loi == QtWidgets.QMessageBox.StandardButton.Yes:

                truy_van = "DELETE FROM Diem WHERE MaSV = ? AND MaMon = ? AND MaGV = ?"

                if not self.db.execute_query(truy_van, (ma_sv, ma_mon, self.ma_gv)):
                    raise Exception("Không thể xóa điểm")

                self.cap_nhat_danh_sach_sinh_vien()
                self.xoa_trang_nhap_lieu()
                QtWidgets.QMessageBox.information(self, "Thành công", "Đã xóa điểm thành công")

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa điểm: {str(e)}")

    # ================================================================
    # 11. XÓA TRẮNG Ô NHẬP
    # ================================================================
    def xoa_trang_nhap_lieu(self):
        self.txtCC.clear()
        self.txtGK.clear()
        self.txtCK.clear()
        self.txtNX.clear()

    # ================================================================
    # 12. ĐÓNG KẾT NỐI DATABASE KHI TẮT FORM
    # ================================================================
    def closeEvent(self, su_kien):
        try:
            self.db.close()
        except:
            pass
        su_kien.accept()


# ================================================================
# CHẠY CHƯƠNG TRÌNH ĐỘC LẬP
# ================================================================
if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = NhapDiem("GV001")
    window.show()
    sys.exit(app.exec())
