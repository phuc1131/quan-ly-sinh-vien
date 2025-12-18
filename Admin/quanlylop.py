import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox  # Dùng để hiển thị hộp thoại thông báo, cảnh báo, lỗi
from database import Database  # Import lớp Database để thao tác với cơ sở dữ liệu

class QuanLyLop(QtWidgets.QMainWindow):
    """
    Lớp Quản Lý Lớp Học
    Cung cấp giao diện quản lý lớp: thêm, sửa, xóa, hiển thị dữ liệu lớp.
    """

    def __init__(self, trang_chu_window):
        super().__init__()

        # Load file giao diện .ui
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "quanlylop.ui")
        uic.loadUi(ui_path, self)

        # Khởi tạo đối tượng Database
        self.db = Database()

        # Lưu tham chiếu đến cửa sổ Trang Chủ để quay lại
        self.trang_chu_window = trang_chu_window

        # ==========================
        # Kết nối các nút với hàm xử lý
        # ==========================
        self.btnThem.clicked.connect(self.them_lop)
        self.btnSua.clicked.connect(self.sua_lop)
        self.btnXoa.clicked.connect(self.xoa_lop)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # Kết nối sự kiện khi chọn dòng trong bảng hiển thị lớp
        self.dgvQLL.itemSelectionChanged.connect(self.khi_chon_dong)

        # Kết nối sự kiện tìm kiếm (Enter hoặc thay đổi text)
        self.txtSearch.returnPressed.connect(self.tim_kiem)
        self.txtSearch.textChanged.connect(self.tim_kiem)

        # Load dữ liệu ban đầu
        self.load_data()
        self.load_khoa()  # Load danh sách khoa vào ComboBox

    # ==========================
    # Hàm chuyển về Trang Chủ
    # ==========================
    def tro_ve_trang_chu(self):
        """Hiển thị lại Trang Chủ và đóng cửa sổ QuanLyLop"""
        self.trang_chu_window.show()
        self.close()

    # ==========================
    # Tìm kiếm lớp
    # ==========================
    def tim_kiem(self):
        """Tìm kiếm lớp theo mã lớp hoặc tên lớp"""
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
            # Tìm kiếm lớp theo mã hoặc tên, không phân biệt hoa thường
            cursor.execute(
                "SELECT MaLop, TenLop, MaKhoa FROM LopHoc "
                "WHERE UPPER(MaLop) LIKE ? OR UPPER(TenLop) LIKE ?",
                (f"%{search_text}%", f"%{search_text}%")
            )
            rows = cursor.fetchall()

            # Hiển thị kết quả lên bảng
            self.dgvQLL.setRowCount(len(rows))
            self.dgvQLL.setColumnCount(3)
            self.dgvQLL.setHorizontalHeaderLabels(["Mã Lớp", "Tên Lớp", "Mã Khoa"])
            self.dgvQLL.verticalHeader().setVisible(False)

            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvQLL.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            if len(rows) == 0:
                QMessageBox.information(self, "Thông báo", "Không tìm thấy lớp nào!")
            else:
                print(f"✅ Tìm kiếm thành công! Hiển thị {len(rows)} kết quả.")
                # Tự động chọn dòng đầu tiên nếu có kết quả
                self.dgvQLL.selectRow(0)
                self.khi_chon_dong()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tìm kiếm: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load dữ liệu lớp
    # ==========================
    def load_data(self):
        """Tải danh sách lớp từ CSDL vào bảng"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaLop, TenLop, MaKhoa FROM LopHoc")
            rows = cursor.fetchall()

            # Cấu hình bảng
            self.dgvQLL.setRowCount(len(rows))
            self.dgvQLL.setColumnCount(3)
            self.dgvQLL.setHorizontalHeaderLabels(["Mã Lớp", "Tên Lớp", "Mã Khoa"])
            self.dgvQLL.verticalHeader().setVisible(False)

            # Điền dữ liệu vào bảng
            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvQLL.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            print("✅ Tải dữ liệu lớp thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu lớp: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load danh sách khoa
    # ==========================
    def load_khoa(self):
        """Tải danh sách khoa vào ComboBox"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaKhoa, TenKhoa FROM Khoa")
            rows = cursor.fetchall()

            self.cbbMaKhoa.clear()
            for ma_khoa, ten_khoa in rows:
                # Hiển thị "MaKhoa - TenKhoa", giá trị thực là ma_khoa
                self.cbbMaKhoa.addItem(f"{ma_khoa} - {ten_khoa}", ma_khoa)

            print("✅ Tải danh sách khoa thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách khoa: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Khi chọn dòng trong bảng
    # ==========================
    def khi_chon_dong(self):
        """Điền thông tin lớp được chọn vào các trường nhập liệu"""
        dong_duoc_chon = self.dgvQLL.currentRow()
        if dong_duoc_chon >= 0:
            self.txtMaLop.setText(self.dgvQLL.item(dong_duoc_chon, 0).text())  # Mã Lớp
            self.txtTenLop.setText(self.dgvQLL.item(dong_duoc_chon, 1).text())  # Tên Lớp
            ma_khoa = self.dgvQLL.item(dong_duoc_chon, 2).text()
            # Chọn khoa tương ứng trong ComboBox
            self.cbbMaKhoa.setCurrentIndex(self.cbbMaKhoa.findData(ma_khoa))

    # ==========================
    # Thêm lớp mới
    # ==========================
    def them_lop(self):
        """Thêm lớp học mới vào CSDL"""
        ma_lop = self.txtMaLop.text().strip()
        ten_lop = self.txtTenLop.text().strip()
        ma_khoa = self.cbbMaKhoa.currentData()  # Lấy dữ liệu từ currentData

        if not ma_lop or not ten_lop or not ma_khoa:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()

            # Kiểm tra mã lớp đã tồn tại
            cursor.execute("SELECT MaLop FROM LopHoc WHERE MaLop = ?", (ma_lop,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Cảnh báo", "Mã lớp đã tồn tại!")
                return

            # Thêm lớp mới
            cursor.execute("INSERT INTO LopHoc (MaLop, TenLop, MaKhoa) VALUES (?, ?, ?)", (ma_lop, ten_lop, ma_khoa))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Thêm lớp thành công: {ma_lop}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thêm lớp: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Sửa thông tin lớp
    # ==========================
    def sua_lop(self):
        """Cập nhật thông tin lớp"""
        ma_lop = self.txtMaLop.text().strip()
        ten_lop = self.txtTenLop.text().strip()
        ma_khoa = self.cbbMaKhoa.currentData()

        if not ma_lop or not ten_lop or not ma_khoa:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("UPDATE LopHoc SET TenLop = ?, MaKhoa = ? WHERE MaLop = ?", (ten_lop, ma_khoa, ma_lop))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Cập nhật lớp thành công: {ma_lop}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật lớp: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa lớp
    # ==========================
    def xoa_lop(self):
        """Xóa lớp khỏi CSDL"""
        ma_lop = self.txtMaLop.text().strip()

        if not ma_lop:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn lớp để xóa!")
            return

        # Hỏi xác nhận trước khi xóa
        reply = QMessageBox.question(self, "Xác nhận", f"Bạn có chắc muốn xóa lớp {ma_lop}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.No:
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến SQL Server!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM LopHoc WHERE MaLop = ?", (ma_lop,))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Xóa lớp thành công: {ma_lop}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa lớp: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa dữ liệu nhập liệu
    # ==========================
    def clear_inputs(self):
        """Xóa các trường nhập liệu"""
        self.txtMaLop.clear()
        self.txtTenLop.clear()
        self.cbbMaKhoa.setCurrentIndex(0)

# ==========================
# Chạy chương trình
# ==========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    trang_chu = QtWidgets.QMainWindow()  # Tạo cửa sổ Trang Chủ
    window = QuanLyLop(trang_chu)  # Tạo cửa sổ QuanLyLop
    window.show()
    sys.exit(app.exec())
