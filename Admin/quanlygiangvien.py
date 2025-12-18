import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox  # Dùng để hiển thị hộp thoại thông báo, cảnh báo, lỗi
from database import Database  # Import lớp Database để thao tác với cơ sở dữ liệu

class QLGV(QtWidgets.QMainWindow):
    """
    Lớp Quản Lý Giảng Viên (QLGV)
    Cung cấp giao diện quản lý giảng viên: thêm, sửa, xóa, hiển thị dữ liệu.
    """

    def __init__(self, trang_chu_window):
        super().__init__()

        # Load file giao diện .ui
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "quanlygiangvien.ui")
        uic.loadUi(ui_path, self)

        # Khởi tạo đối tượng Database để thao tác SQL Server
        self.db = Database()

        # Lưu tham chiếu đến cửa sổ Trang Chủ để có thể quay lại
        self.trang_chu_window = trang_chu_window

        # ==========================
        # Kết nối các nút với hàm xử lý
        # ==========================
        self.btnThem.clicked.connect(self.them_giang_vien)
        self.btnSua.clicked.connect(self.sua_giang_vien)
        self.btnXoa.clicked.connect(self.xoa_giang_vien)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # Kết nối sự kiện khi chọn dòng trong bảng hiển thị giảng viên
        self.dgvQLGV.itemSelectionChanged.connect(self.khi_chon_dong)

        # Load dữ liệu ban đầu
        self.load_data()  # Tải danh sách giảng viên
        self.load_khoa()  # Tải danh sách khoa

    # ==========================
    # Hàm chuyển về Trang Chủ
    # ==========================
    def tro_ve_trang_chu(self):
        """Hiển thị lại Trang Chủ và đóng cửa sổ QLGV"""
        self.trang_chu_window.show()
        self.close()

    # ==========================
    # Load dữ liệu ComboBox Khoa
    # ==========================
    def load_khoa(self):
        """Tải danh sách khoa từ CSDL vào ComboBox"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaKhoa, TenKhoa FROM Khoa")  # Lấy mã và tên khoa
            rows = cursor.fetchall()

            self.cbbMaKhoa.clear()
            for ma_khoa, ten_khoa in rows:
                # Hiển thị dưới dạng "Mã - Tên", giá trị thực dùng MaKhoa
                self.cbbMaKhoa.addItem(f"{ma_khoa} - {ten_khoa}", ma_khoa)

            print("✅ Tải danh sách khoa thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách khoa: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load dữ liệu giảng viên
    # ==========================
    def load_data(self):
        """Tải danh sách giảng viên từ CSDL vào bảng hiển thị"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT MaGV, HoTen, NgaySinh, GioiTinh, SoDienThoai, DiaChi, Email, TrinhDo, MaKhoa FROM GiangVien"
            )
            rows = cursor.fetchall()

            # Cấu hình bảng
            self.dgvQLGV.setRowCount(len(rows))
            self.dgvQLGV.setColumnCount(9)
            self.dgvQLGV.setHorizontalHeaderLabels([
                "Mã GV", "Họ tên", "Ngày sinh", "Giới tính",
                "SĐT", "Địa chỉ", "Email", "Trình độ", "Mã khoa"
            ])
            self.dgvQLGV.verticalHeader().setVisible(False)

            # Điền dữ liệu vào bảng
            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvQLGV.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            print("✅ Tải dữ liệu giảng viên thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Khi chọn dòng trong bảng
    # ==========================
    def khi_chon_dong(self):
        """Điền thông tin giảng viên được chọn từ bảng vào các trường nhập liệu"""
        dong_duoc_chon = self.dgvQLGV.currentRow()
        if dong_duoc_chon >= 0:
            self.txtMaGV.setText(self.dgvQLGV.item(dong_duoc_chon, 0).text())
            self.txtTenGV.setText(self.dgvQLGV.item(dong_duoc_chon, 1).text())

            # Xử lý ngày sinh
            ngay_sinh_text = self.dgvQLGV.item(dong_duoc_chon, 2).text()
            from PyQt6.QtCore import QDate
            ngay_sinh = QDate.fromString(ngay_sinh_text, "yyyy-MM-dd")
            if ngay_sinh.isValid():
                self.dtNSGV.setDate(ngay_sinh)

            # Giới tính
            gioi_tinh = self.dgvQLGV.item(dong_duoc_chon, 3).text()
            self.rbtnNam.setChecked(gioi_tinh == "Nam")
            self.rbtnNu.setChecked(gioi_tinh == "Nữ")

            self.txtSDTGV.setText(self.dgvQLGV.item(dong_duoc_chon, 4).text())
            self.txtDCGV.setText(self.dgvQLGV.item(dong_duoc_chon, 5).text())
            self.txtEmail.setText(self.dgvQLGV.item(dong_duoc_chon, 6).text())
            self.cbbTDGV.setCurrentText(self.dgvQLGV.item(dong_duoc_chon, 7).text())
            ma_khoa = self.dgvQLGV.item(dong_duoc_chon, 8).text()
            self.cbbMaKhoa.setCurrentIndex(self.cbbMaKhoa.findData(ma_khoa))

    # ==========================
    # Thêm giảng viên
    # ==========================
    def them_giang_vien(self):
        """Thêm giảng viên vào CSDL và tạo tài khoản mặc định"""
        ma_gv = self.txtMaGV.text().strip()
        ho_ten = self.txtTenGV.text().strip()
        gioi_tinh = "Nam" if self.rbtnNam.isChecked() else "Nữ"
        ngay_sinh = self.dtNSGV.date().toString("yyyy-MM-dd")
        sdt = self.txtSDTGV.text().strip()
        dia_chi = self.txtDCGV.text().strip()
        email = self.txtEmail.text().strip()
        trinh_do = self.cbbTDGV.currentText()
        ma_khoa = self.cbbMaKhoa.currentData()

        # Kiểm tra dữ liệu bắt buộc
        if not ma_gv or not ho_ten or not email or not sdt or not ma_khoa:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()

            # Kiểm tra giảng viên đã tồn tại
            cursor.execute("SELECT MaGV FROM GiangVien WHERE MaGV = ?", (ma_gv,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Cảnh báo", "Mã giảng viên đã tồn tại!")
                return

            # Thêm giảng viên
            cursor.execute(
                "INSERT INTO GiangVien (MaGV, HoTen, GioiTinh, NgaySinh, SoDienThoai, DiaChi, Email, TrinhDo, MaKhoa) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (ma_gv, ho_ten, gioi_tinh, ngay_sinh, sdt, dia_chi, email, trinh_do, ma_khoa)
            )

            # Tạo tài khoản mặc định với username = password = MaGV
            cursor.execute(
                "INSERT INTO TaiKhoan (ten_dang_nhap, mat_khau, loai_tai_khoan) VALUES (?, ?, ?)",
                (ma_gv, ma_gv, 'giangvien')
            )

            conn.commit()
            QMessageBox.information(self, "Thành công", f"Thêm giảng viên và tạo tài khoản thành công: {ma_gv}")

            # Reload dữ liệu và xóa các trường nhập liệu
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thêm giảng viên: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Sửa giảng viên
    # ==========================
    def sua_giang_vien(self):
        """Cập nhật thông tin giảng viên"""
        ma_gv = self.txtMaGV.text().strip()
        if not ma_gv:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn giảng viên để sửa!")
            return

        ho_ten = self.txtTenGV.text().strip()
        gioi_tinh = "Nam" if self.rbtnNam.isChecked() else "Nữ"
        ngay_sinh = self.dtNSGV.date().toString("yyyy-MM-dd")
        sdt = self.txtSDTGV.text().strip()
        dia_chi = self.txtDCGV.text().strip()
        email = self.txtEmail.text().strip()
        trinh_do = self.cbbTDGV.currentText()
        ma_khoa = self.cbbMaKhoa.currentData()

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE GiangVien SET HoTen=?, GioiTinh=?, NgaySinh=?, SoDienThoai=?, DiaChi=?, Email=?, TrinhDo=?, MaKhoa=? "
                "WHERE MaGV=?",
                (ho_ten, gioi_tinh, ngay_sinh, sdt, dia_chi, email, trinh_do, ma_khoa, ma_gv)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Cập nhật giảng viên thành công: {ma_gv}")

            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật giảng viên: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa giảng viên
    # ==========================
    def xoa_giang_vien(self):
        """Xóa giảng viên và tài khoản liên quan"""
        ma_gv = self.txtMaGV.text().strip()
        if not ma_gv:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn giảng viên để xóa!")
            return

        # Xác nhận xóa
        reply = QMessageBox.question(
            self, "Xác nhận", f"Bạn có chắc muốn xóa giảng viên {ma_gv}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.No:
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM GiangVien WHERE MaGV = ?", (ma_gv,))
            cursor.execute("DELETE FROM TaiKhoan WHERE ten_dang_nhap = ?", (ma_gv,))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Xóa giảng viên thành công: {ma_gv}")

            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa giảng viên: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa dữ liệu nhập liệu
    # ==========================
    def clear_inputs(self):
        """Xóa và reset các trường nhập liệu về mặc định"""
        self.txtMaGV.clear()
        self.txtTenGV.clear()
        self.dtNSGV.setDate(QtWidgets.QDateEdit().date().currentDate())  # Reset ngày sinh
        self.rbtnNam.setChecked(True)  # Chọn giới tính Nam mặc định
        self.txtSDTGV.clear()
        self.txtDCGV.clear()
        self.txtEmail.clear()
        self.cbbTDGV.setCurrentIndex(0)  # Reset trình độ
        self.cbbMaKhoa.setCurrentIndex(0)  # Reset khoa

# ==========================
# Chạy chương trình
# ==========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    trang_chu = QtWidgets.QMainWindow()  # Tạo cửa sổ Trang Chủ
    window = QLGV(trang_chu)  # Tạo cửa sổ QLGV
    window.show()
    sys.exit(app.exec())
