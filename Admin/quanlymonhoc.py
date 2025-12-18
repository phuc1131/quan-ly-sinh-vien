import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox  # Dùng để hiển thị hộp thoại thông báo, cảnh báo, lỗi
from database import Database  # Import lớp Database để thao tác với CSDL

class QLMH(QtWidgets.QMainWindow):
    """
    Lớp Quản Lý Môn Học
    Cung cấp giao diện quản lý môn học: thêm, sửa, xóa, hiển thị dữ liệu.
    """

    def __init__(self, trang_chu_window):
        super().__init__()

        # Load file giao diện .ui
        ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "quanlymonhoc.ui")
        uic.loadUi(ui_path, self)

        # Khởi tạo đối tượng Database
        self.db = Database()

        # Lưu tham chiếu đến cửa sổ Trang Chủ để quay lại
        self.trang_chu_window = trang_chu_window

        # ==========================
        # Kết nối các nút với hàm xử lý
        # ==========================
        self.btnThem.clicked.connect(self.them_mon_hoc)
        self.btnSua.clicked.connect(self.sua_mon_hoc)
        self.btnXoa.clicked.connect(self.xoa_mon_hoc)
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # Kết nối sự kiện khi chọn dòng trong bảng hiển thị môn học
        self.dgvQLMH.itemSelectionChanged.connect(self.khi_chon_dong)

        # Kết nối sự kiện tìm kiếm (Enter hoặc thay đổi text)
        self.txtSearch.returnPressed.connect(self.tim_kiem)
        self.txtSearch.textChanged.connect(self.tim_kiem)

        # Load dữ liệu ban đầu
        self.load_data()
        self.load_khoa()     # Load danh sách khoa vào ComboBox
        self.load_hoc_ky()   # Load học kỳ vào ComboBox

    # ==========================
    # Hàm chuyển về Trang Chủ
    # ==========================
    def tro_ve_trang_chu(self):
        """Hiển thị lại Trang Chủ và đóng cửa sổ QLMH"""
        if self.trang_chu_window:
            self.trang_chu_window.show()
        self.close()

    # ==========================
    # Tìm kiếm môn học
    # ==========================
    def tim_kiem(self):
        """Tìm kiếm môn học theo mã môn hoặc tên môn"""
        search_text = self.txtSearch.text().strip().upper()
        if not search_text:
            self.load_data()
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT MaMon, TenMon, HocKy, SoTinChi, MaKhoa FROM MonHoc "
                "WHERE UPPER(MaMon) LIKE ? OR UPPER(TenMon) LIKE ?",
                (f"%{search_text}%", f"%{search_text}%")
            )
            rows = cursor.fetchall()

            # Hiển thị dữ liệu lên bảng
            self.dgvQLMH.setRowCount(len(rows))
            self.dgvQLMH.setColumnCount(5)
            self.dgvQLMH.setHorizontalHeaderLabels(["Mã Môn", "Tên Môn", "Học Kỳ", "Số Tín Chỉ", "Mã Khoa"])
            self.dgvQLMH.verticalHeader().setVisible(False)

            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvQLMH.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            if len(rows) == 0:
                QMessageBox.information(self, "Thông báo", "Không tìm thấy môn học nào!")
            else:
                print(f"✅ Tìm kiếm thành công! Hiển thị {len(rows)} kết quả.")
                self.dgvQLMH.selectRow(0)
                self.khi_chon_dong()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tìm kiếm: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load dữ liệu môn học
    # ==========================
    def load_data(self):
        """Tải danh sách môn học từ CSDL vào bảng"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaMon, TenMon, HocKy, SoTinChi, MaKhoa FROM MonHoc")
            rows = cursor.fetchall()

            self.dgvQLMH.setRowCount(len(rows))
            self.dgvQLMH.setColumnCount(5)
            self.dgvQLMH.setHorizontalHeaderLabels(["Mã Môn", "Tên Môn", "Học Kỳ", "Số Tín Chỉ", "Mã Khoa"])
            self.dgvQLMH.verticalHeader().setVisible(False)

            for row_idx, row_data in enumerate(rows):
                for col_idx, col_data in enumerate(row_data):
                    self.dgvQLMH.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(col_data)))

            print("✅ Tải dữ liệu môn học thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải dữ liệu: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load danh sách khoa
    # ==========================
    def load_khoa(self):
        """Tải danh sách khoa vào ComboBox"""
        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT MaKhoa, TenKhoa FROM Khoa")
            rows = cursor.fetchall()

            self.cbbMaKhoa.clear()
            for ma_khoa, ten_khoa in rows:
                self.cbbMaKhoa.addItem(f"{ma_khoa} - {ten_khoa}", ma_khoa)

            print("✅ Tải danh sách khoa thành công!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi tải danh sách khoa: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Load học kỳ
    # ==========================
    def load_hoc_ky(self):
        """Tải danh sách học kỳ vào ComboBox"""
        self.cbbHocKy.clear()
        self.cbbHocKy.addItem("Học kỳ 1", 1)
        self.cbbHocKy.addItem("Học kỳ 2", 2)

    # ==========================
    # Khi chọn dòng trong bảng
    # ==========================
    def khi_chon_dong(self):
        """Điền thông tin môn học được chọn vào các trường nhập liệu"""
        dong_duoc_chon = self.dgvQLMH.currentRow()
        if dong_duoc_chon >= 0:
            self.txtMaMonHoc.setText(self.dgvQLMH.item(dong_duoc_chon, 0).text())
            self.txtTenMon.setText(self.dgvQLMH.item(dong_duoc_chon, 1).text())
            hoc_ky = int(self.dgvQLMH.item(dong_duoc_chon, 2).text())
            self.cbbHocKy.setCurrentIndex(self.cbbHocKy.findData(hoc_ky))
            self.txtTinChi.setText(self.dgvQLMH.item(dong_duoc_chon, 3).text())
            ma_khoa = self.dgvQLMH.item(dong_duoc_chon, 4).text()
            self.cbbMaKhoa.setCurrentIndex(self.cbbMaKhoa.findData(ma_khoa))

    # ==========================
    # Thêm môn học
    # ==========================
    def them_mon_hoc(self):
        """Thêm môn học vào CSDL"""
        ma_mon = self.txtMaMonHoc.text().strip()
        ten_mon = self.txtTenMon.text().strip()
        so_tin_chi = self.txtTinChi.text().strip()
        hoc_ky = self.cbbHocKy.currentData()
        ma_khoa = self.cbbMaKhoa.currentData()

        if not ma_mon or not ten_mon or not so_tin_chi or not hoc_ky or not ma_khoa:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng nhập đầy đủ thông tin!")
            return

        # Kiểm tra số tín chỉ hợp lệ
        try:
            so_tin_chi = int(so_tin_chi)
            if so_tin_chi <= 0:
                QMessageBox.warning(self, "Cảnh báo", "Số tín chỉ phải lớn hơn 0!")
                return
        except ValueError:
            QMessageBox.warning(self, "Cảnh báo", "Số tín chỉ phải là số nguyên!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            # Kiểm tra mã môn học đã tồn tại chưa
            cursor.execute("SELECT MaMon FROM MonHoc WHERE MaMon = ?", (ma_mon,))
            if cursor.fetchone():
                QMessageBox.warning(self, "Cảnh báo", "Mã môn học đã tồn tại!")
                return

            # Thêm môn học
            cursor.execute(
                "INSERT INTO MonHoc (MaMon, TenMon, HocKy, SoTinChi, MaKhoa) VALUES (?, ?, ?, ?, ?)",
                (ma_mon, ten_mon, hoc_ky, so_tin_chi, ma_khoa)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Thêm môn học thành công: {ma_mon}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thêm môn học: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Sửa môn học
    # ==========================
    def sua_mon_hoc(self):
        """Cập nhật thông tin môn học"""
        ma_mon = self.txtMaMonHoc.text().strip()
        ten_mon = self.txtTenMon.text().strip()
        so_tin_chi = self.txtTinChi.text().strip()
        hoc_ky = self.cbbHocKy.currentData()
        ma_khoa = self.cbbMaKhoa.currentData()

        if not ma_mon:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn môn học để sửa!")
            return

        try:
            so_tin_chi = int(so_tin_chi)
            if so_tin_chi <= 0:
                QMessageBox.warning(self, "Cảnh báo", "Số tín chỉ phải lớn hơn 0!")
                return
        except ValueError:
            QMessageBox.warning(self, "Cảnh báo", "Số tín chỉ phải là số nguyên!")
            return

        conn = self.db.get_connection()
        if not conn:
            QMessageBox.critical(self, "Lỗi", "Không thể kết nối đến CSDL!")
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE MonHoc SET TenMon = ?, HocKy = ?, SoTinChi = ?, MaKhoa = ? WHERE MaMon = ?",
                (ten_mon, hoc_ky, so_tin_chi, ma_khoa, ma_mon)
            )
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Cập nhật môn học thành công: {ma_mon}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật môn học: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa môn học
    # ==========================
    def xoa_mon_hoc(self):
        """Xóa môn học khỏi CSDL"""
        ma_mon = self.txtMaMonHoc.text().strip()

        if not ma_mon:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn môn học để xóa!")
            return

        reply = QMessageBox.question(
            self, "Xác nhận", f"Bạn có chắc muốn xóa môn học {ma_mon}?",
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
            cursor.execute("DELETE FROM MonHoc WHERE MaMon = ?", (ma_mon,))
            conn.commit()
            QMessageBox.information(self, "Thành công", f"Xóa môn học thành công: {ma_mon}")
            self.load_data()
            self.clear_inputs()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi xóa môn học: {str(e)}")
        finally:
            conn.close()

    # ==========================
    # Xóa dữ liệu nhập liệu
    # ==========================
    def clear_inputs(self):
        """Xóa các trường nhập liệu"""
        self.txtMaMonHoc.clear()
        self.txtTenMon.clear()
        self.txtTinChi.clear()
        self.cbbHocKy.setCurrentIndex(0)
        self.cbbMaKhoa.setCurrentIndex(0)

# ==========================
# Chạy chương trình
# ==========================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    trang_chu = None  # Nếu có màn hình Trang Chủ, thay thế bằng đối tượng tương ứng
    window = QLMH(trang_chu)
    window.show()
    sys.exit(app.exec())
