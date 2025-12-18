import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox  # Dùng để hiển thị thông báo lỗi/thành công
from database import Database  # Lớp Database để thao tác với SQL Server

class PhanCongGiangDay(QtWidgets.QMainWindow):
    # =========================================================
    # 1. HÀM KHỞI TẠO — LOAD UI, KẾT NỐI DATABASE, KẾT NỐI NÚT
    # =========================================================
    def __init__(self, trang_chu_window):
        super().__init__()
        # Load file UI
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "Phanconggiangday.ui")
        uic.loadUi(ui_path, self)

        self.db = Database()  # Khởi tạo kết nối cơ sở dữ liệu
        self.trang_chu_window = trang_chu_window  # Lưu tham chiếu tới Trang Chủ

        # ===============================
        # 2. KẾT NỐI NÚT VỚI HÀM XỬ LÝ
        # ===============================
        self.btnThem.clicked.connect(self.them_phan_cong)
        self.btnSua.clicked.connect(self.sua_phan_cong)
        self.btnXoa.clicked.connect(self.xoa_phan_cong)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # ===============================
        # 3. KẾT NỐI COMBOBOX & SỰ KIỆN BẢNG
        # ===============================
        self.cbbMaGV.currentIndexChanged.connect(self.load_lop_hoc)
        self.cbbMaGV.currentIndexChanged.connect(self.load_mon_hoc)
        self.dgvPCGD.itemSelectionChanged.connect(self.khi_chon_dong)
        self.txtSearch.returnPressed.connect(self.tim_kiem)
        self.txtSearch.textChanged.connect(self.tim_kiem)

        # ===============================
        # 4. TẢI DỮ LIỆU BAN ĐẦU
        # ===============================
        self.load_data()
        self.load_giang_vien()

    # =========================================================
    # 5. QUAY VỀ TRANG CHỦ
    # =========================================================
    def tro_ve_trang_chu(self):
        """Hiển thị lại Trang Chủ và đóng cửa sổ hiện tại"""
        self.trang_chu_window.show()
        self.close()

    # =========================================================
    # 6. LOAD TOÀN BỘ PHÂN CÔNG GIẢNG DẠY
    # =========================================================
    def load_data(self):
        """Hiển thị danh sách phân công giảng dạy trong bảng"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaPC, MaGV, MaMon, MaLop, HocKy, NamHoc FROM PhanCongGiangDay")
            rows = cursor.fetchall()

            # Cấu hình bảng
            self.dgvPCGD.setRowCount(len(rows))
            self.dgvPCGD.setColumnCount(6)
            self.dgvPCGD.setHorizontalHeaderLabels(["Mã PC", "Mã GV", "Mã Môn", "Mã Lớp", "Học Kỳ", "Năm Học"])
            self.dgvPCGD.verticalHeader().setVisible(False)

            # Đổ dữ liệu
            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvPCGD.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            print("✅ Tải dữ liệu phân công giảng dạy thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu phân công giảng dạy: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 7. TÌM KIẾM PHÂN CÔNG
    # =========================================================
    def tim_kiem(self):
        """Tìm kiếm phân công theo mã giảng viên"""
        search_text = self.txtSearch.text().strip().upper()
        if not search_text:
            self.load_data()
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT MaPC, MaGV, MaMon, MaLop, HocKy, NamHoc FROM PhanCongGiangDay WHERE UPPER(MaGV) LIKE ?",
                (f"%{search_text}%",)
            )
            rows = cursor.fetchall()

            self.dgvPCGD.setRowCount(len(rows))
            self.dgvPCGD.setColumnCount(6)
            self.dgvPCGD.setHorizontalHeaderLabels(["Mã PC", "Mã GV", "Mã Môn", "Mã Lớp", "Học Kỳ", "Năm Học"])
            self.dgvPCGD.verticalHeader().setVisible(False)

            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvPCGD.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            if len(rows) == 0:
                QMessageBox.information(self, "Thông báo", "Không tìm thấy phân công nào!")
            else:
                self.dgvPCGD.selectRow(0)
                self.khi_chon_dong()
                print(f"✅ Tìm kiếm thành công! Hiển thị {len(rows)} kết quả.")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tìm kiếm: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 8. LOAD DANH SÁCH GIẢNG VIÊN
    # =========================================================
    def load_giang_vien(self):
        """Hiển thị tất cả giảng viên trong ComboBox"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaGV FROM GiangVien")
            rows = cursor.fetchall()

            self.cbbMaGV.clear()
            for row in rows:
                self.cbbMaGV.addItem(row[0])

            print("✅ Tải danh sách giảng viên thành công!")
            if self.cbbMaGV.count() > 0:
                self.load_lop_hoc()
                self.load_mon_hoc()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách giảng viên: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 9. LOAD MÔN HỌC THEO KHOA GIẢNG VIÊN
    # =========================================================
    def load_mon_hoc(self):
        ma_gv = self.cbbMaGV.currentText().strip()
        if not ma_gv:
            self.cbbMaMon.clear()
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaKhoa FROM GiangVien WHERE MaGV = ?", (ma_gv,))
            row = cursor.fetchone()
            if not row:
                self.cbbMaMon.clear()
                return
            ma_khoa = row[0]

            cursor.execute("SELECT MaMon FROM MonHoc WHERE MaKhoa = ?", (ma_khoa,))
            rows = cursor.fetchall()

            self.cbbMaMon.clear()
            for row in rows:
                self.cbbMaMon.addItem(row[0])

            print(f"✅ Tải danh sách môn học khoa {ma_khoa} thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách môn học: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 10. LOAD LỚP HỌC THEO KHOA GIẢNG VIÊN
    # =========================================================
    def load_lop_hoc(self):
        ma_gv = self.cbbMaGV.currentText().strip()
        if not ma_gv:
            self.cbbMaLop.clear()
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaKhoa FROM GiangVien WHERE MaGV = ?", (ma_gv,))
            row = cursor.fetchone()
            if not row:
                self.cbbMaLop.clear()
                return
            ma_khoa = row[0]

            cursor.execute("SELECT MaLop FROM LopHoc WHERE MaKhoa = ?", (ma_khoa,))
            rows = cursor.fetchall()

            self.cbbMaLop.clear()
            for row in rows:
                self.cbbMaLop.addItem(row[0])

            print(f"✅ Tải danh sách lớp khoa {ma_khoa} thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách lớp học: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 11. HIỂN THỊ DỮ LIỆU KHI CHỌN DÒNG
    # =========================================================
    def khi_chon_dong(self):
        """Điền dữ liệu từ bảng vào các trường nhập liệu"""
        dong_duoc_chon = self.dgvPCGD.currentRow()
        if dong_duoc_chon >= 0:
            self.txtMaPC.setText(self.dgvPCGD.item(dong_duoc_chon, 0).text())
            ma_gv = self.dgvPCGD.item(dong_duoc_chon, 1).text()
            self.cbbMaGV.setCurrentIndex(self.cbbMaGV.findText(ma_gv))
            self.load_mon_hoc()
            self.load_lop_hoc()
            ma_mon = self.dgvPCGD.item(dong_duoc_chon, 2).text()
            self.cbbMaMon.setCurrentIndex(self.cbbMaMon.findText(ma_mon))
            ma_lop = self.dgvPCGD.item(dong_duoc_chon, 3).text()
            self.cbbMaLop.setCurrentIndex(self.cbbMaLop.findText(ma_lop))
            self.txtHK.setText(self.dgvPCGD.item(dong_duoc_chon, 4).text())
            self.txtNamHoc.setText(self.dgvPCGD.item(dong_duoc_chon, 5).text())

    # =========================================================
    # 12. THÊM PHÂN CÔNG
    # =========================================================
    def them_phan_cong(self):
        """Thêm phân công giảng dạy mới vào CSDL"""
        ma_pc = self.txtMaPC.text().strip()
        ma_gv = self.cbbMaGV.currentText().strip()
        ma_mon = self.cbbMaMon.currentText().strip()
        ma_lop = self.cbbMaLop.currentText().strip()
        hoc_ky = self.txtHK.text().strip()
        nam_hoc = self.txtNamHoc.text().strip()

        if not ma_pc or not ma_gv or not ma_mon or not ma_lop or not hoc_ky or not nam_hoc:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            # Kiểm tra trùng mã PC
            cursor.execute("SELECT COUNT(*) FROM PhanCongGiangDay WHERE MaPC = ?", (ma_pc,))
            if cursor.fetchone()[0] > 0:
                QMessageBox.warning(self, "Cảnh báo", "Mã phân công đã tồn tại!")
                return

            # Thêm phân công mới
            cursor.execute(
                "INSERT INTO PhanCongGiangDay (MaPC, MaGV, MaMon, MaLop, HocKy, NamHoc) VALUES (?, ?, ?, ?, ?, ?)",
                (ma_pc, ma_gv, ma_mon, ma_lop, hoc_ky, nam_hoc)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Thêm phân công thành công: {ma_pc}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thêm phân công giảng dạy: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 13. SỬA PHÂN CÔNG
    # =========================================================
    def sua_phan_cong(self):
        """Cập nhật phân công giảng dạy đã chọn"""
        ma_pc = self.txtMaPC.text().strip()
        ma_gv = self.cbbMaGV.currentText().strip()
        ma_mon = self.cbbMaMon.currentText().strip()
        ma_lop = self.cbbMaLop.currentText().strip()
        hoc_ky = self.txtHK.text().strip()
        nam_hoc = self.txtNamHoc.text().strip()

        if not ma_pc:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn phân công để sửa!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE PhanCongGiangDay SET MaGV = ?, MaMon = ?, MaLop = ?, HocKy = ?, NamHoc = ? WHERE MaPC = ?",
                (ma_gv, ma_mon, ma_lop, hoc_ky, nam_hoc, ma_pc)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Cập nhật phân công thành công: {ma_pc}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật phân công giảng dạy: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 14. XÓA PHÂN CÔNG
    # =========================================================
    def xoa_phan_cong(self):
        """Xóa phân công giảng dạy đã chọn"""
        ma_pc = self.txtMaPC.text().strip()
        if not ma_pc:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn phân công để xóa!")
            return

        reply = QMessageBox.question(self, "Xác nhận",
                                     f"Bạn có chắc muốn xóa phân công {ma_pc}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.No:
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM PhanCongGiangDay WHERE MaPC = ?", (ma_pc,))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Xóa phân công thành công: {ma_pc}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa phân công giảng dạy: {str(e)}")
        finally:
            conn.close()

    # =========================================================
    # 15. XÓA NỘI DUNG TRƯỜNG NHẬP LIỆU
    # =========================================================
    def clear_inputs(self):
        """Xóa các trường nhập liệu và reset ComboBox"""
        self.txtMaPC.clear()
        self.cbbMaGV.setCurrentIndex(0)
        self.load_lop_hoc()
        self.load_mon_hoc()
        self.cbbMaMon.setCurrentIndex(0)
        self.cbbMaLop.setCurrentIndex(0)
        self.txtHK.clear()
        self.txtNamHoc.clear()


# =========================================================
# 16. CHẠY TEST
# =========================================================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    trang_chu = QtWidgets.QMainWindow()
    window = PhanCongGiangDay(trang_chu)
    window.show()
    sys.exit(app.exec())
