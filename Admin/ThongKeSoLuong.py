import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem, QMessageBox
from PyQt6.QtCore import Qt
from database import Database

class ThongKeSoLuong(QMainWindow):
    """
    Cửa sổ Thống Kê Số Lượng:
    - Thống kê số lượng Sinh Viên, Giảng Viên, Môn Học theo từng Khoa
    """
    def __init__(self, trang_chu_window=None):
        super().__init__()
        try:
            ui_path = os.path.join(os.path.dirname(__file__), "..", "ADMIN.GUI", "ThongKeSoLuong.ui")
            uic.loadUi(ui_path, self)
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể tải giao diện: {str(e)}")
            return

        self.db = Database()
        self.trang_chu_window = trang_chu_window

        # Kết nối nút Thoát
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)

        # Hiển thị thống kê khi mở cửa sổ
        self.thong_ke_so_luong()

    # -----------------------------
    # Quay về Trang Chủ
    # -----------------------------
    def tro_ve_trang_chu(self):
        if self.trang_chu_window:
            self.trang_chu_window.show()
        self.close()

    # -----------------------------
    # Thống kê số lượng
    # -----------------------------
    def thong_ke_so_luong(self):
        """Hiển thị thống kê số lượng sinh viên, giảng viên, môn học theo khoa"""
        try:
            # Truy vấn số lượng sinh viên theo khoa
            query_sv = """
                SELECT k.MaKhoa, k.TenKhoa, COUNT(sv.MaSV) as SoSinhVien
                FROM Khoa k
                LEFT JOIN LopHoc lh ON k.MaKhoa = lh.MaKhoa
                LEFT JOIN SinhVien sv ON lh.MaLop = sv.MaLop
                GROUP BY k.MaKhoa, k.TenKhoa
            """

            # Truy vấn số lượng giảng viên theo khoa
            query_gv = """
                SELECT k.MaKhoa, COUNT(gv.MaGV) as SoGiangVien
                FROM Khoa k
                LEFT JOIN GiangVien gv ON k.MaKhoa = gv.MaKhoa
                GROUP BY k.MaKhoa
            """

            # Truy vấn số lượng môn học theo khoa
            query_mh = """
                SELECT k.MaKhoa, COUNT(mh.MaMon) as SoMonHoc
                FROM Khoa k
                LEFT JOIN MonHoc mh ON k.MaKhoa = mh.MaKhoa
                GROUP BY k.MaKhoa
            """

            # Lấy dữ liệu
            danh_sach_khoa = self.db.fetch_all(query_sv) or []
            thong_ke_gv = self.db.fetch_all(query_gv) or []
            thong_ke_mh = self.db.fetch_all(query_mh) or []

            # Tạo dict tiện tra cứu
            so_giang_vien = {row[0]: row[1] for row in thong_ke_gv}
            so_mon_hoc = {row[0]: row[1] for row in thong_ke_mh}

            # Thiết lập bảng
            self.dgvThongKe.setColumnCount(5)
            self.dgvThongKe.setHorizontalHeaderLabels([
                "Mã Khoa", "Tên Khoa", "Số Sinh Viên", "Số Giảng Viên", "Số Môn Học"
            ])
            self.dgvThongKe.setRowCount(len(danh_sach_khoa))

            for row_idx, (ma_khoa, ten_khoa, so_sv) in enumerate(danh_sach_khoa):
                self.dgvThongKe.setItem(row_idx, 0, QTableWidgetItem(ma_khoa))
                self.dgvThongKe.setItem(row_idx, 1, QTableWidgetItem(ten_khoa))
                self.dgvThongKe.setItem(row_idx, 2, QTableWidgetItem(str(so_sv)))
                self.dgvThongKe.setItem(row_idx, 3, QTableWidgetItem(str(so_giang_vien.get(ma_khoa, 0))))
                self.dgvThongKe.setItem(row_idx, 4, QTableWidgetItem(str(so_mon_hoc.get(ma_khoa, 0))))

            # Bảng chỉ đọc
            for r in range(self.dgvThongKe.rowCount()):
                for c in range(self.dgvThongKe.columnCount()):
                    item = self.dgvThongKe.item(r, c)
                    if item:
                        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)

            # Tự động điều chỉnh kích thước cột
            self.dgvThongKe.resizeColumnsToContents()
            print("✅ Thống kê số lượng thành công!")

        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thực hiện thống kê: {str(e)}")

    # -----------------------------
    # Đóng cửa sổ
    # -----------------------------
    def closeEvent(self, event):
        try:
            self.db.close()
        except:
            pass
        event.accept()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = ThongKeSoLuong()
    window.show()
    sys.exit(app.exec())
