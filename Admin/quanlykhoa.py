import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox  # Dùng để hiển thị hộp thoại thông báo, cảnh báo, lỗi
from database import Database  # Import lớp Database để thao tác với cơ sở dữ liệu

class QuanLyKhoa(QtWidgets.QMainWindow):
    """
    Lớp Quản Lý Khoa
    Cung cấp giao diện quản lý khoa: thêm, sửa, xóa, hiển thị dữ liệu.
    """

    def __init__(self, trang_chu_window):
        super().__init__()

        # Load file giao diện .ui
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "quanlykhoa.ui")
        uic.loadUi(ui_path, self)

        # Khởi tạo đối tượng Database
        self.db = Database()

        # Lưu tham chiếu đến cửa sổ Trang Chủ để có thể quay lại
        self.trang_chu_window = trang_chu_window

        # ==========================
        # Kết nối các nút với hàm xử lý
        # ==========================
        self.btnThem.clicked.connect(self.them_khoa)
        self.btnSua.clicked.connect(self.sua_khoa)
        self.btnXoa.clicked.connect(self.xoa_khoa)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # Kết nối sự kiện khi chọn dòng trong bảng hiển thị khoa
        self.dgvQLK.itemSelectionChanged.connect(self.khi_chon_dong)

        # Kết nối sự kiện tìm kiếm (Enter hoặc thay đổi text)
        self.txtSearch.returnPressed.connect(self.tim_kiem)
        self.txtSearch.textChanged.connect(self.tim_kiem)

        # Load dữ liệu ban đầu
        self.load_data()

    # ==========================
    # Hàm chuyển về Trang Chủ
    # ==========================
    def tro_ve_trang_chu(self):
        """Hiển thị lại Trang Chủ và đóng cửa sổ QuanLyKhoa"""
        self.trang_chu_window.show()
        self.close()

    # ==========================
    # Tìm kiếm khoa
    # ==========================
    def tim_kiem(self):
        """Tìm kiếm khoa theo mã khoa hoặc tên khoa"""
        search_text = self.txtSearch.text().strip().upper()
        if not search_text:
            self.load_data()  # Nếu không có text, tải lại toàn bộ dữ liệu
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            # Tìm kiếm khoa theo mã hoặc tên, không phân biệt hoa thường
            cursor.execute(
                "SELECT MaKhoa, TenKhoa FROM Khoa "
                "WHERE UPPER(MaKhoa) LIKE ? OR UPPER(TenKhoa) LIKE ?",
                (f"%{search_text}%", f"%{search_text}%")
            )
            rows = cursor.fetchall()

            # Hiển thị kết quả lên bảng
            self.dgvQLK.setRowCount(len(rows))
            self.dgvQLK.setColumnCount(2)
            self.dgvQLK.setHorizontalHeaderLabels(["Mã Khoa", "Tên Khoa"])
            self.dgvQLK.verticalHeader().setVisible(False)

            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvQLK.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            if len(rows) == 0:
                QMessageBox.information(self, "Thông báo", "Không tìm thấy khoa nào!")
            else:
                print(f"✅ Tìm kiếm thành công! Hiển thị {len(rows)} kết quả.")
                # Tự động chọn dòng đầu tiên nếu có kết quả
                self.dgvQLK.selectRow(0)
                self.khi_chon_dong()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tìm kiếm: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load dữ liệu khoa
    # ==========================
    def load_data(self):
        """Tải danh sách khoa từ CSDL vào bảng"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaKhoa, TenKhoa FROM Khoa")
            rows = cursor.fetchall()

            # Cấu hình bảng
            self.dgvQLK.setRowCount(len(rows))
            self.dgvQLK.setColumnCount(2)
            self.dgvQLK.setHorizontalHeaderLabels(["Mã Khoa", "Tên Khoa"])
            self.dgvQLK.verticalHeader().setVisible(False)

            # Điền dữ liệu vào bảng
            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvQLK.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            print("✅ Tải dữ liệu khoa thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu khoa: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Khi chọn dòng trong bảng
    # ==========================
    def khi_chon_dong(self):
        """Điền thông tin khoa được chọn vào các trường nhập liệu"""
        dong_duoc_chon = self.dgvQLK.currentRow()
        if dong_duoc_chon >= 0:
            self.txtMaKhoa.setText(self.dgvQLK.item(dong_duoc_chon, 0).text())
            self.txtTenKhoa.setText(self.dgvQLK.item(dong_duoc_chon, 1).text())

    # ==========================
    # Thêm khoa mới
    # ==========================
    def them_khoa(self):
        """Thêm khoa mới vào CSDL"""
        ma_khoa = self.txtMaKhoa.text().strip()
        ten_khoa = self.txtTenKhoa.text().strip()

        if not ma_khoa or not ten_khoa:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()

            # Kiểm tra mã khoa đã tồn tại
            cursor.execute("SELECT MaKhoa FROM Khoa WHERE MaKhoa = ?", (ma_khoa,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Cảnh báo", "Mã khoa đã tồn tại!")
                return

            # Thêm khoa mới
            cursor.execute("INSERT INTO Khoa (MaKhoa, TenKhoa) VALUES (?, ?)", (ma_khoa, ten_khoa))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Thêm khoa thành công: {ten_khoa}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thêm khoa: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Sửa thông tin khoa
    # ==========================
    def sua_khoa(self):
        """Cập nhật thông tin khoa"""
        ma_khoa = self.txtMaKhoa.text().strip()
        ten_khoa = self.txtTenKhoa.text().strip()

        if not ma_khoa or not ten_khoa:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE Khoa SET TenKhoa = ? WHERE MaKhoa = ?", (ten_khoa, ma_khoa))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Cập nhật khoa thành công: {ma_khoa}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật khoa: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa khoa
    # ==========================
    def xoa_khoa(self):
        """Xóa khoa khỏi CSDL"""
        ma_khoa = self.txtMaKhoa.text().strip()

        if not ma_khoa:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn khoa để xóa!")
            return

        # Xác nhận xóa
        reply = QMessageBox.question(self, "Xác nhận", f"Bạn có chắc muốn xóa khoa {ma_khoa}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.No:
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Khoa WHERE MaKhoa = ?", (ma_khoa,))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Xóa khoa thành công: {ma_khoa}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa khoa: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa dữ liệu nhập liệu
    # ==========================
    def clear_inputs(self):
        """Xóa các trường nhập liệu"""
        self.txtMaKhoa.clear()
        self.txtTenKhoa.clear()

# ==========================
# Chạy chương trình
# ==========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    trang_chu = QtWidgets.QMainWindow()  # Tạo cửa sổ Trang Chủ
    window = QuanLyKhoa(trang_chu)  # Tạo cửa sổ QuanLyKhoa
    window.show()
    sys.exit(app.exec())
