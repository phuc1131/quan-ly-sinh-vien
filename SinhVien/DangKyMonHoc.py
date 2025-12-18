import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox, QTableWidgetItem
from database import Database


class DangKyMonHoc(QtWidgets.QMainWindow):
    def __init__(self, ma_sv, trang_chu_window):
        super().__init__()

        # Load UI
        ui_path = os.path.join(os.path.dirname(__file__), "..", "GUI_SinhVien", "DangKyMonHoc.ui")
        uic.loadUi(ui_path, self)

        # Lưu thông tin sinh viên
        self.ma_sv = ma_sv
        self.trang_chu_window = trang_chu_window
        self.db = Database()

        # Gán sự kiện
        self.load_hoc_ky()
        self.cbbHocKy.currentIndexChanged.connect(self.load_mon_hoc)
        self.btnDangKy.clicked.connect(self.dang_ky_mon_hoc)
        self.btnThoat.clicked.connect(self.tro_ve_trang_sinhvien)
        self.btnHuyDK.clicked.connect(self.huy_dang_ky)

        # Hiển thị danh sách đã đăng ký
        self.hien_thi_danh_sach_dang_ky()

    # ================================================================
    # 1. QUAY VỀ TRANG CHỦ SINH VIÊN
    # ================================================================
    def tro_ve_trang_sinhvien(self):
        """Quay về màn hình Trang Chủ Sinh Viên"""
        if self.trang_chu_window:
            self.trang_chu_window.show()
        self.close()

    # ================================================================
    # 2. LOAD DANH SÁCH HỌC KỲ
    # ================================================================
    def load_hoc_ky(self):
        """Load danh sách học kỳ vào combobox"""
        self.cbbHocKy.clear()
        self.cbbHocKy.addItem("Chọn học kỳ", None)

        # Giả sử có 2 học kỳ
        for i in range(1, 3):
            self.cbbHocKy.addItem(f"Học kỳ {i}", i)

    # ================================================================
    # 3. LOAD DANH SÁCH MÔN HỌC THEO HỌC KỲ + KHOA
    # ================================================================
    def load_mon_hoc(self):
        """Load môn học theo học kỳ và khoa của lớp sinh viên"""

        hoc_ky = self.cbbHocKy.currentData()
        self.cbbDKmonhoc.clear()

        if hoc_ky is None:
            self.cbbDKmonhoc.addItem("Vui lòng chọn học kỳ", None)
            return

        # Lấy mã lớp
        query_lop = "SELECT MaLop FROM SinhVien WHERE MaSV = ?"
        ma_lop = self.db.fetch_one(query_lop, (self.ma_sv,))
        if not ma_lop:
            QMessageBox.critical(self, "Lỗi", "Không tìm thấy lớp của sinh viên!")
            return
        ma_lop = ma_lop[0]

        # Lấy mã khoa
        query_khoa = "SELECT MaKhoa FROM LopHoc WHERE MaLop = ?"
        ma_khoa = self.db.fetch_one(query_khoa, (ma_lop,))
        if not ma_khoa:
            QMessageBox.critical(self, "Lỗi", "Không tìm thấy khoa của lớp!")
            return
        ma_khoa = ma_khoa[0]

        # Lấy danh sách môn
        query = """
            SELECT MaMon, TenMon 
            FROM MonHoc 
            WHERE HocKy = ? AND MaKhoa = ?
        """
        ds_mon = self.db.fetch_all(query, (hoc_ky, ma_khoa))

        # Đổ vào combobox
        if not ds_mon:
            self.cbbDKmonhoc.addItem("Không có môn học", None)
        else:
            for ma_mon, ten_mon in ds_mon:
                self.cbbDKmonhoc.addItem(ten_mon, ma_mon)

    # ================================================================
    # 4. ĐĂNG KÝ MÔN HỌC
    # ================================================================
    def dang_ky_mon_hoc(self):
        """Xử lý đăng ký môn học"""

        ma_mon = self.cbbDKmonhoc.currentData()
        hoc_ky = self.cbbHocKy.currentData()

        # Kiểm tra nhập liệu
        if not ma_mon or not hoc_ky:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn học kỳ và môn học!")
            return

        # Kiểm tra đã đăng ký chưa
        query_check = """
            SELECT TenMon 
            FROM DangKyMonHoc dkmh
            JOIN MonHoc mh ON dkmh.MaMon = mh.MaMon
            WHERE dkmh.MaSV = ? AND dkmh.MaMon = ? AND dkmh.HocKy = ?
        """
        check = self.db.fetch_one(query_check, (self.ma_sv, ma_mon, hoc_ky))

        if check:
            ten_mon = check[0]
            QMessageBox.warning(self, "Cảnh báo",
                                f"Môn '{ten_mon}' đã được đăng ký trong học kỳ {hoc_ky}!")
            return

        # Thực hiện đăng ký
        query_insert = """
            INSERT INTO DangKyMonHoc (MaSV, MaMon, HocKy, NamHoc) 
            VALUES (?, ?, ?, YEAR(GETDATE()))
        """

        if self.db.execute_query(query_insert, (self.ma_sv, ma_mon, hoc_ky)):
            QMessageBox.information(self, "Thành công", "Đăng ký thành công!")
            self.hien_thi_danh_sach_dang_ky()
        else:
            QMessageBox.critical(self, "Lỗi", "Không thể đăng ký môn học!")

    # ================================================================
    # 5. HIỂN THỊ DANH SÁCH MÔN HỌC ĐÃ ĐĂNG KÝ
    # ================================================================
    def hien_thi_danh_sach_dang_ky(self):
        """Hiển thị danh sách môn học đã đăng ký"""

        query = """
            SELECT mh.MaMon, mh.TenMon, mh.SoTinChi, dkmh.HocKy 
            FROM DangKyMonHoc dkmh
            JOIN MonHoc mh ON dkmh.MaMon = mh.MaMon
            WHERE dkmh.MaSV = ?
        """
        ds = self.db.fetch_all(query, (self.ma_sv,))

        self.dgvDKMH.setRowCount(len(ds))
        self.dgvDKMH.setColumnCount(4)
        self.dgvDKMH.setHorizontalHeaderLabels(["Mã môn", "Tên môn", "Số tín chỉ", "Học kỳ"])

        for row, (ma_mon, ten_mon, stc, hoc_ky) in enumerate(ds):
            self.dgvDKMH.setItem(row, 0, QTableWidgetItem(ma_mon))
            self.dgvDKMH.setItem(row, 1, QTableWidgetItem(ten_mon))
            self.dgvDKMH.setItem(row, 2, QTableWidgetItem(str(stc)))
            self.dgvDKMH.setItem(row, 3, QTableWidgetItem(str(hoc_ky)))

    # ================================================================
    # 6. HỦY ĐĂNG KÝ MÔN HỌC
    # ================================================================
    def huy_dang_ky(self):
        """Hủy đăng ký môn học"""

        dong = self.dgvDKMH.currentRow()
        if dong < 0:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn môn để hủy!")
            return

        ma_mon = self.dgvDKMH.item(dong, 0).text()
        ten_mon = self.dgvDKMH.item(dong, 1).text()
        hoc_ky = int(self.dgvDKMH.item(dong, 3).text())

        # Xác nhận
        xac_nhan = QMessageBox.question(
            self, "Xác nhận",
            f"Hủy đăng ký môn '{ten_mon}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if xac_nhan == QMessageBox.StandardButton.Yes:
            query = "DELETE FROM DangKyMonHoc WHERE MaSV = ? AND MaMon = ? AND HocKy = ?"
            if self.db.execute_query(query, (self.ma_sv, ma_mon, hoc_ky)):
                QMessageBox.information(self, "Thành công", "Đã hủy đăng ký!")
                self.hien_thi_danh_sach_dang_ky()
            else:
                QMessageBox.critical(self, "Lỗi", "Không thể hủy đăng ký môn học!")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    msv = input("Nhập mã sinh viên test: ")
    window = DangKyMonHoc(msv, None)
    window.show()
    sys.exit(app.exec())
