import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import QMessageBox
from database import Database

class QLSV(QtWidgets.QMainWindow):
    """
    Lớp Quản Lý Sinh Viên
    Cung cấp giao diện quản lý sinh viên: thêm, sửa, xóa, tìm kiếm, hiển thị dữ liệu.
    """

    def __init__(self, trang_chu_window):
        super().__init__()

        # Load file giao diện .ui
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "quanlysinhvien.ui")
        uic.loadUi(ui_path, self)

        # Khởi tạo đối tượng Database
        self.db = Database()

        # Lưu tham chiếu đến Trang Chủ
        self.trang_chu_window = trang_chu_window

        # ==========================
        # Kết nối các nút với hàm xử lý
        # ==========================
        self.btnThem.clicked.connect(self.them_sinh_vien)
        self.btnSua.clicked.connect(self.sua_sinh_vien)
        self.btnXoa.clicked.connect(self.xoa_sinh_vien)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # Khi chọn dòng trong bảng
        self.dgvQLSV.itemSelectionChanged.connect(self.khi_chon_dong)

        # Tìm kiếm khi Enter hoặc thay đổi text
        self.txtSearch.returnPressed.connect(self.tim_kiem)
        self.txtSearch.textChanged.connect(self.tim_kiem)

        # Load dữ liệu ban đầu
        self.load_data()
        self.load_lop()

    # ==========================
    # Hàm quay về Trang Chủ
    # ==========================
    def tro_ve_trang_chu(self):
        """Hiển thị Trang Chủ và đóng QLSV"""
        if self.trang_chu_window:
            self.trang_chu_window.show()
        self.close()

    # ==========================
    # Tìm kiếm sinh viên
    # ==========================
    def tim_kiem(self):
        """Tìm kiếm sinh viên theo mã hoặc họ tên"""
        search_text = self.txtSearch.text().strip().upper()
        if not search_text:
            self.load_data()
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT MaSV, HoTen, NgaySinh, GioiTinh, DiaChi, Email, SoDienThoai, MaLop "
                "FROM SinhVien WHERE UPPER(MaSV) LIKE ? OR UPPER(HoTen) LIKE ?",
                (f"%{search_text}%", f"%{search_text}%")
            )
            rows = cursor.fetchall()

            # Hiển thị dữ liệu lên bảng
            self.dgvQLSV.setRowCount(len(rows))
            self.dgvQLSV.setColumnCount(8)
            self.dgvQLSV.setHorizontalHeaderLabels(
                ["Mã SV", "Họ tên", "Ngày sinh", "Giới tính", "Địa chỉ", "Email", "Số ĐT", "Mã Lớp"]
            )
            self.dgvQLSV.verticalHeader().setVisible(False)

            for r_idx, r_data in enumerate(rows):
                for c_idx, c_data in enumerate(r_data):
                    self.dgvQLSV.setItem(r_idx, c_idx, QtWidgets.QTableWidgetItem(str(c_data)))

            if len(rows) == 0:
                QMessageBox.information(self, "Thông báo", "Không tìm thấy sinh viên nào!")
            else:
                self.dgvQLSV.selectRow(0)
                self.khi_chon_dong()
                print(f"✅ Tìm kiếm thành công: {len(rows)} kết quả")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tìm kiếm: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load dữ liệu sinh viên
    # ==========================
    def load_data(self):
        """Tải danh sách sinh viên vào bảng"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối CSDL!")
            return
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaSV, HoTen, NgaySinh, GioiTinh, DiaChi, Email, SoDienThoai, MaLop FROM SinhVien")
            rows = cursor.fetchall()

            self.dgvQLSV.setRowCount(len(rows))
            self.dgvQLSV.setColumnCount(8)
            self.dgvQLSV.setHorizontalHeaderLabels(
                ["Mã SV", "Họ tên", "Ngày sinh", "Giới tính", "Địa chỉ", "Email", "Số ĐT", "Mã Lớp"]
            )
            self.dgvQLSV.verticalHeader().setVisible(False)

            for r_idx, r_data in enumerate(rows):
                for c_idx, c_data in enumerate(r_data):
                    self.dgvQLSV.setItem(r_idx, c_idx, QtWidgets.QTableWidgetItem(str(c_data)))

            print("✅ Tải dữ liệu sinh viên thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load danh sách lớp
    # ==========================
    def load_lop(self):
        """Tải danh sách lớp vào ComboBox"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối CSDL!")
            return
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaLop, TenLop FROM LopHoc")
            rows = cursor.fetchall()

            self.cbbMaLop.clear()
            for ma_lop, ten_lop in rows:
                self.cbbMaLop.addItem(f"{ma_lop} - {ten_lop}", ma_lop)

            print("✅ Tải danh sách lớp thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách lớp: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Khi chọn dòng trong bảng
    # ==========================
    def khi_chon_dong(self):
        """Điền thông tin sinh viên được chọn vào form"""
        r = self.dgvQLSV.currentRow()
        if r < 0:
            return

        self.txtMSV.setText(self.dgvQLSV.item(r, 0).text())
        self.txtTenSV.setText(self.dgvQLSV.item(r, 1).text())
        ngay_sinh = QDate.fromString(self.dgvQLSV.item(r, 2).text(), "yyyy-MM-dd")
        self.dtNgaySinh.setDate(ngay_sinh)
        gioi_tinh = self.dgvQLSV.item(r, 3).text()
        self.rbtnNam.setChecked(gioi_tinh == "Nam")
        self.rbtnNu.setChecked(gioi_tinh == "Nữ")
        self.txtDCSV.setText(self.dgvQLSV.item(r, 4).text())
        self.txtEmailSV.setText(self.dgvQLSV.item(r, 5).text())
        self.txtSDTSV.setText(self.dgvQLSV.item(r, 6).text())
        ma_lop = self.dgvQLSV.item(r, 7).text()
        self.cbbMaLop.setCurrentIndex(self.cbbMaLop.findData(ma_lop))

    # ==========================
    # Thêm sinh viên
    # ==========================
    def them_sinh_vien(self):
        """Thêm sinh viên vào CSDL và tạo tài khoản"""
        ma_sv = self.txtMSV.text().strip()
        ho_ten = self.txtTenSV.text().strip()
        ngay_sinh = self.dtNgaySinh.date().toString("yyyy-MM-dd")
        gioi_tinh = "Nam" if self.rbtnNam.isChecked() else "Nữ"
        dia_chi = self.txtDCSV.text().strip()
        email = self.txtEmailSV.text().strip()
        so_dien_thoai = self.txtSDTSV.text().strip()
        ma_lop = self.cbbMaLop.currentData()

        if not ma_sv or not ho_ten or not email or not so_dien_thoai or not ma_lop:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối CSDL!")
            return

        try:
            cursor = conn.cursor()
            # Kiểm tra tồn tại
            cursor.execute("SELECT MaSV FROM SinhVien WHERE MaSV = ?", (ma_sv,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Cảnh báo", "Mã sinh viên đã tồn tại!")
                return

            # Thêm SinhVien
            cursor.execute(
                "INSERT INTO SinhVien (MaSV, HoTen, NgaySinh, GioiTinh, DiaChi, Email, SoDienThoai, MaLop) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (ma_sv, ho_ten, ngay_sinh, gioi_tinh, dia_chi, email, so_dien_thoai, ma_lop)
            )

            # Thêm TaiKhoan
            cursor.execute(
                "INSERT INTO TaiKhoan (ten_dang_nhap, mat_khau, loai_tai_khoan) VALUES (?, ?, ?)",
                (ma_sv, ma_sv, 'sinhvien')
            )

            conn.commit()
            QMessageBox.information(self, "Thành công", f"Thêm sinh viên và tạo tài khoản thành công: {ma_sv}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thêm sinh viên: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Sửa sinh viên
    # ==========================
    def sua_sinh_vien(self):
        ma_sv = self.txtMSV.text().strip()
        if not ma_sv:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn sinh viên để sửa!")
            return

        ho_ten = self.txtTenSV.text().strip()
        ngay_sinh = self.dtNgaySinh.date().toString("yyyy-MM-dd")
        gioi_tinh = "Nam" if self.rbtnNam.isChecked() else "Nữ"
        dia_chi = self.txtDCSV.text().strip()
        email = self.txtEmailSV.text().strip()
        so_dien_thoai = self.txtSDTSV.text().strip()
        ma_lop = self.cbbMaLop.currentData()

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE SinhVien SET HoTen = ?, NgaySinh = ?, GioiTinh = ?, DiaChi = ?, Email = ?, SoDienThoai = ?, MaLop = ? WHERE MaSV = ?",
                (ho_ten, ngay_sinh, gioi_tinh, dia_chi, email, so_dien_thoai, ma_lop, ma_sv)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Cập nhật sinh viên thành công: {ma_sv}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật sinh viên: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa sinh viên
    # ==========================
    def xoa_sinh_vien(self):
        ma_sv = self.txtMSV.text().strip()
        if not ma_sv:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn sinh viên để xóa!")
            return

        reply = QMessageBox.question(
            self, "Xác nhận", f"Bạn có chắc muốn xóa sinh viên {ma_sv}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.No:
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM SinhVien WHERE MaSV = ?", (ma_sv,))
            cursor.execute("DELETE FROM TaiKhoan WHERE ten_dang_nhap = ?", (ma_sv,))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Xóa sinh viên thành công: {ma_sv}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa sinh viên: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa dữ liệu nhập liệu
    # ==========================
    def clear_inputs(self):
        """Xóa các trường nhập liệu và đặt giá trị mặc định"""
        self.txtMSV.clear()
        self.txtTenSV.clear()
        self.dtNgaySinh.setDate(QDate.currentDate())
        self.rbtnNam.setChecked(True)
        self.rbtnNu.setChecked(False)
        self.txtDCSV.clear()
        self.txtEmailSV.clear()
        self.txtSDTSV.clear()
        self.cbbMaLop.setCurrentIndex(0)

# ==========================
# Chạy chương trình
# ==========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    trang_chu = QtWidgets.QMainWindow()
    window = QLSV(trang_chu)
    window.show()
    sys.exit(app.exec())
