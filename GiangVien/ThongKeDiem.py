import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem, QMessageBox
from PyQt6.QtCore import Qt
from database import Database

class ThongKeDiem(QMainWindow):

    # =========================================================
    # 1. HÀM KHỞI TẠO — TẢI GIAO DIỆN + THIẾT LẬP DỮ LIỆU BAN ĐẦU
    # =========================================================
    def __init__(self, ma_gv, trang_chu_window=None):
        super().__init__()
        try:
            # Tải file UI
            ui_path = os.path.join(os.path.dirname(__file__), "..", "GUI_GiangVien", "ThongKeDiem.ui")
            uic.loadUi(ui_path, self)
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể tải ThongKeDiem.ui: {str(e)}")
            return

        self.ma_gv = ma_gv
        self.db = Database()
        self.trang_chu_window = trang_chu_window

        # ==========================
        # 2. KẾT NỐI CÁC SỰ KIỆN NÚT
        # ==========================
        self.btnThoat.clicked.connect(self.tro_ve_trang_chu)        # Nút quay về trang chủ
        self.btnLuuThongKe.clicked.connect(self.luu_thong_ke)       # Nút lưu thống kê

        # ==========================
        # 3. GỌI HÀM THỐNG KÊ ĐỂ HIỂN THỊ LÊN GIAO DIỆN
        # ==========================
        self.thong_ke_diem()

    # =========================================================
    # 4. CHỨC NĂNG: QUAY VỀ TRANG CHỦ GIẢNG VIÊN
    # =========================================================
    def tro_ve_trang_chu(self):
        if self.trang_chu_window:
            self.trang_chu_window.show()  # Hiện cửa sổ trang chủ
        self.close()                       # Đóng cửa sổ thống kê

    # =========================================================
    # 5. CHỨC NĂNG: THỰC HIỆN TRUY VẤN THỐNG KÊ ĐIỂM
    # =========================================================
    def thong_ke_diem(self):
        """Thống kê điểm trung bình các lớp/môn mà giảng viên đang dạy"""
        try:
            query = """
                SELECT 
                    lh.MaLop, lh.TenLop, mh.MaMon, mh.TenMon, pcgd.HocKy, pcgd.NamHoc,
                    AVG(d.DiemTongKet) as DiemTrungBinh
                FROM PhanCongGiangDay pcgd
                JOIN MonHoc mh ON pcgd.MaMon = mh.MaMon
                JOIN LopHoc lh ON pcgd.MaLop = lh.MaLop
                LEFT JOIN Diem d ON pcgd.MaMon = d.MaMon 
                                 AND pcgd.MaLop = lh.MaLop 
                                 AND pcgd.MaGV = d.MaGV
                WHERE pcgd.MaGV = ?
                GROUP BY lh.MaLop, lh.TenLop, mh.MaMon, mh.TenMon, pcgd.HocKy, pcgd.NamHoc
                HAVING COUNT(d.MaDiem) > 0
                ORDER BY lh.MaLop, mh.MaMon
            """

            # Truy vấn dữ liệu thống kê
            danh_sach_thong_ke = self.db.fetch_all(query, (self.ma_gv,))

            # ==========================================
            # 6. HIỂN THỊ DỮ LIỆU THỐNG KÊ LÊN TABLEVIEW
            # ==========================================
            self.dgvThongKeDiem.setColumnCount(7)
            self.dgvThongKeDiem.setHorizontalHeaderLabels([
                "Mã Lớp", "Tên Lớp", "Mã Môn", "Tên Môn", "Học Kỳ", "Năm Học", "Điểm Trung Bình"
            ])
            self.dgvThongKeDiem.setRowCount(len(danh_sach_thong_ke))

            # Gán dữ liệu từng ô
            for row, data in enumerate(danh_sach_thong_ke):
                for col, value in enumerate(data):
                    item = QTableWidgetItem(str(value) if value is not None else "N/A")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)  # Không cho sửa
                    self.dgvThongKeDiem.setItem(row, col, item)

            # Tự canh chỉnh cột
            self.dgvThongKeDiem.resizeColumnsToContents()

            # Lưu dữ liệu tạm để dùng khi nhấn "LƯU THỐNG KÊ"
            self.danh_sach_thong_ke = danh_sach_thong_ke

        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi thực hiện thống kê điểm: {str(e)}")

    # =========================================================
    # 7. CHỨC NĂNG: LƯU KẾT QUẢ THỐNG KÊ VÀO CƠ SỞ DỮ LIỆU
    # =========================================================
    def luu_thong_ke(self):
        """Lưu kết quả thống kê vào bảng ThongKeDiem"""
        try:
            # Kiểm tra có dữ liệu để lưu hay không
            if not hasattr(self, "danh_sach_thong_ke") or not self.danh_sach_thong_ke:
                QMessageBox.warning(self, "Thông báo", "Không có dữ liệu thống kê để lưu!")
                return

            # Xóa thống kê cũ của giảng viên (tránh trùng lặp)
            self.db.execute("DELETE FROM ThongKeDiem WHERE MaGV = ?", (self.ma_gv,))

            # Ghi từng dòng thống kê vào bảng
            for record in self.danh_sach_thong_ke:
                ma_lop, ten_lop, ma_mon, ten_mon, hoc_ky, nam_hoc, diem_tb = record
                insert_query = """
                    INSERT INTO ThongKeDiem 
                    (MaGV, MaLop, TenLop, MaMon, TenMon, HocKy, NamHoc, DiemTrungBinh)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """
                self.db.execute(insert_query, (
                    self.ma_gv, ma_lop, ten_lop, ma_mon, ten_mon, hoc_ky, nam_hoc, diem_tb
                ))

            QMessageBox.information(self, "Thành công", "Đã lưu kết quả thống kê vào cơ sở dữ liệu!")

        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Không thể lưu thống kê: {str(e)}")

    # =========================================================
    # 8. SỰ KIỆN ĐÓNG CỬA SỔ — GIẢI PHÓNG DATABASE
    # =========================================================
    def closeEvent(self, event):
        try:
            self.db.close()
        except:
            pass
        event.accept()


# ======================================
# 9. CHẠY CHƯƠNG TRÌNH (TEST ĐỘC LẬP)
# ======================================
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = ThongKeDiem("GV001")
    window.show()
    sys.exit(app.exec())
