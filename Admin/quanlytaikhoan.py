import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox
from database import Database

class QLTK(QtWidgets.QMainWindow):
    """
    Lớp Quản Lý Tài Khoản
    Cho phép tạo, sửa, xóa tài khoản và hiển thị danh sách tài khoản.
    """

    def __init__(self, trang_chu_window):
        super().__init__()

        # Load giao diện .ui
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "quanlytaikhoan.ui")
        uic.loadUi(ui_path, self)

        # Khởi tạo kết nối CSDL
        self.db = Database()
        self.trang_chu_window = trang_chu_window

        # ==========================
        # Khởi tạo combobox loại tài khoản
        # ==========================
        self.cbbPosi.clear()
        self.cbbPosi.addItems(["admin", "giangvien", "sinhvien"])

        # ==========================
        # Kết nối các nút với hàm xử lý
        # ==========================
        self.btnTaoTK.clicked.connect(self.tao_tai_khoan)
        self.btnSua.clicked.connect(self.sua_tai_khoan)
        self.btnXoa.clicked.connect(self.xoa_tai_khoan)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # Khi chọn dòng trong bảng
        self.dgvQLTK.itemSelectionChanged.connect(self.khi_chon_dong)

        # Load dữ liệu khi khởi động
        self.load_data()

    # ==========================
    # Quay về Trang Chủ
    # ==========================
    def tro_ve_trang_chu(self):
        """Hiển thị Trang Chủ và đóng QLTK"""
        if self.trang_chu_window:
            self.trang_chu_window.show()
        self.close()

    # ==========================
    # Load dữ liệu tài khoản
    # ==========================
    def load_data(self):
        """Tải danh sách tài khoản vào bảng"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, ten_dang_nhap, mat_khau, loai_tai_khoan, ngay_tao FROM TaiKhoan")
            rows = cursor.fetchall()

            self.dgvQLTK.setRowCount(len(rows))
            self.dgvQLTK.setColumnCount(5)
            self.dgvQLTK.setHorizontalHeaderLabels(["ID", "Tên Đăng Nhập", "Mật Khẩu", "Loại TK", "Ngày Tạo"])
            self.dgvQLTK.verticalHeader().setVisible(False)

            for r_idx, r_data in enumerate(rows):
                for c_idx, c_data in enumerate(r_data):
                    self.dgvQLTK.setItem(r_idx, c_idx, QtWidgets.QTableWidgetItem(str(c_data)))

            print("✅ Tải dữ liệu tài khoản thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Khi chọn dòng trong bảng
    # ==========================
    def khi_chon_dong(self):
        """Điền thông tin tài khoản được chọn vào form"""
        r = self.dgvQLTK.currentRow()
        if r < 0:
            return
        self.txtUser.setText(self.dgvQLTK.item(r, 1).text())
        self.txtPass.setText(self.dgvQLTK.item(r, 2).text())
        self.cbbPosi.setCurrentText(self.dgvQLTK.item(r, 3).text())

    # ==========================
    # Thêm tài khoản
    # ==========================
    def tao_tai_khoan(self):
        tai_khoan = self.txtUser.text().strip()
        mat_khau = self.txtPass.text().strip()
        loai_tai_khoan = self.cbbPosi.currentText().strip()

        if not tai_khoan or not mat_khau or not loai_tai_khoan:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối SQL Server!")
            return

        try:
            cursor = conn.cursor()

            # Kiểm tra tài khoản đã tồn tại chưa
            cursor.execute("SELECT ten_dang_nhap FROM TaiKhoan WHERE ten_dang_nhap = ?", (tai_khoan,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Cảnh báo", "Tên đăng nhập đã tồn tại!")
                return

            cursor.execute(
                "INSERT INTO TaiKhoan (ten_dang_nhap, mat_khau, loai_tai_khoan) VALUES (?, ?, ?)",
                (tai_khoan, mat_khau, loai_tai_khoan)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Tạo tài khoản thành công: {tai_khoan}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tạo tài khoản: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Sửa tài khoản
    # ==========================
    def sua_tai_khoan(self):
        tai_khoan = self.txtUser.text().strip()
        if not tai_khoan:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn tài khoản để sửa!")
            return

        mat_khau = self.txtPass.text().strip()
        loai_tai_khoan = self.cbbPosi.currentText().strip()

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE TaiKhoan SET mat_khau = ?, loai_tai_khoan = ?, ngay_tao = GETDATE() WHERE ten_dang_nhap = ?",
                (mat_khau, loai_tai_khoan, tai_khoan)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Cập nhật tài khoản thành công: {tai_khoan}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật tài khoản: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa tài khoản
    # ==========================
    def xoa_tai_khoan(self):
        tai_khoan = self.txtUser.text().strip()
        if not tai_khoan:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn tài khoản để xóa!")
            return

        reply = QMessageBox.question(
            self, "Xác nhận", f"Bạn có chắc muốn xóa tài khoản {tai_khoan}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.No:
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM TaiKhoan WHERE ten_dang_nhap = ?", (tai_khoan,))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Xóa tài khoản thành công: {tai_khoan}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa tài khoản: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa dữ liệu nhập liệu
    # ==========================
    def clear_inputs(self):
        """Xóa các trường nhập liệu"""
        self.txtUser.clear()
        self.txtPass.clear()
        self.cbbPosi.setCurrentIndex(0)


# ==========================
# Chạy chương trình
# ==========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    trang_chu = QtWidgets.QMainWindow()
    window = QLTK(trang_chu)
    window.show()
    sys.exit(app.exec())
