import os
import sys
from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMainWindow, QTableWidgetItem
from PyQt6.QtCore import Qt
from database import Database


class DiemSinhVien(QtWidgets.QMainWindow):

    # =======================================================================
    # 1. KHỞI TẠO GIAO DIỆN - LOAD UI - KẾT NỐI CSDL
    # =======================================================================
    def __init__(self, ma_sv, trang_chu_window=None):
        super().__init__()
        try:
            ui_path = os.path.join(os.path.dirname(__file__),
                                   "..", "GUI_SinhVien", "DiemSinhVien.ui")
            uic.loadUi(ui_path, self)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Không thể tải DiemSinhVien.ui: {str(e)}")
            return

        self.ma_sv = ma_sv
        self.db = Database()
        self.trang_chu_window = trang_chu_window

        # Thiết lập chức năng
        self.thiet_lap_ket_noi()        # Gán sự kiện nút
        self.hien_thi_diem_sinh_vien()  # Hiển thị bảng điểm
        self.cap_nhat_tich_luy()        # Cập nhật thống kê


    # =======================================================================
    # 2. THIẾT LẬP SỰ KIỆN & ĐIỀU HƯỚNG
    # =======================================================================
    def thiet_lap_ket_noi(self):
        """Gán các nút trong giao diện."""
        try:
            self.btnThoat.clicked.connect(self.tro_ve_trang_chu)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi thiết lập sự kiện: {str(e)}")

    def tro_ve_trang_chu(self):
        """Quay về trang chủ."""
        if self.trang_chu_window:
            self.trang_chu_window.show()
        self.close()


    # =======================================================================
    # 3. XỬ LÝ ĐIỂM – QUY ĐỔI THANG ĐIỂM
    # =======================================================================
    def tinh_diem_chu(self, diem):
        """Quy đổi sang điểm chữ (A, B+, B...)."""
        if diem is None:
            return ""
        diem = float(diem)
        if diem >= 8.5: return "A"
        if diem >= 8.0: return "B+"
        if diem >= 7.0: return "B"
        if diem >= 6.5: return "C+"
        if diem >= 5.5: return "C"
        if diem >= 5.0: return "D+"
        if diem >= 4.0: return "D"
        return "F"

    def tinh_diem_thang_4(self, diem):
        """Quy đổi sang thang điểm 4."""
        if diem is None:
            return 0.0
        diem = float(diem)
        if diem >= 8.5: return 4.0
        if diem >= 8.0: return 3.7
        if diem >= 7.0: return 3.0
        if diem >= 6.5: return 2.7
        if diem >= 5.5: return 2.0
        if diem >= 5.0: return 1.7
        if diem >= 4.0: return 1.0
        return 0.0

    def kiem_tra_qua_mon(self, diem):
        """Kiểm tra xem môn có qua hay không."""
        if diem is None:
            return ""
        return "Có" if float(diem) >= 4.0 else "Không"

    def tinh_xep_loai(self, tbc4):
        """Xếp loại học lực."""
        if tbc4 >= 3.6: return "Xuất sắc"
        if tbc4 >= 3.2: return "Giỏi"
        if tbc4 >= 2.5: return "Khá"
        if tbc4 >= 2.0: return "Trung bình"
        return "Yếu"


    # =======================================================================
    # 4. HIỂN THỊ BẢNG ĐIỂM CHI TIẾT
    # =======================================================================
    def hien_thi_diem_sinh_vien(self):
        """Tải dữ liệu điểm từng môn lên bảng."""
        try:
            # Tạo 12 cột
            self.dgvDiem.setColumnCount(12)
            self.dgvDiem.setHorizontalHeaderLabels([
                'Mã Môn', 'Tên Môn', 'Số Tín Chỉ', 'Học Kỳ', 'Năm Học',
                'Điểm CC', 'Điểm GK', 'Điểm CK', 'Điểm Tổng Kết',
                'Điểm Chữ', 'Nhận Xét', 'Qua Môn'
            ])

            # Lấy dữ liệu
            sql = """
                SELECT mh.MaMon, mh.TenMon, mh.SoTinChi,
                       dkmh.HocKy, dkmh.NamHoc,
                       d.DiemChuyenCan, d.DiemGiuaKy, d.DiemCuoiKy,
                       d.DiemTongKet, d.NhanXet
                FROM DangKyMonHoc dkmh
                JOIN MonHoc mh ON dkmh.MaMon = mh.MaMon
                LEFT JOIN Diem d ON dkmh.MaSV = d.MaSV AND dkmh.MaMon = d.MaMon
                WHERE dkmh.MaSV = ?
            """
            danh_sach_mon = self.db.fetch_all(sql, (self.ma_sv,))

            # Không có dữ liệu
            if not danh_sach_mon:
                self.dgvDiem.setRowCount(0)
                QtWidgets.QMessageBox.information(self, "Thông báo", "Bạn chưa đăng ký môn học nào!")
                return

            self.dgvDiem.setRowCount(len(danh_sach_mon))

            # Fill từng dòng
            for row, mon in enumerate(danh_sach_mon):

                # 10 cột đầu
                for col in range(10):
                    value = mon[col] if mon[col] is not None else ""
                    item = QTableWidgetItem(str(value))
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.dgvDiem.setItem(row, col, item)

                # Cột 10: Điểm chữ
                diem_tk = mon[8]
                diem_chu = self.tinh_diem_chu(diem_tk)
                item_chu = QTableWidgetItem(diem_chu)
                item_chu.setFlags(item_chu.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.dgvDiem.setItem(row, 9, item_chu)

                # Cột 11: Nhận xét
                nhan_xet = mon[9]
                item_nx = QTableWidgetItem("" if nhan_xet is None else str(nhan_xet))
                item_nx.setFlags(item_nx.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.dgvDiem.setItem(row, 10, item_nx)

                # Cột 12: Qua môn
                qua_mon = self.kiem_tra_qua_mon(diem_tk)
                item_qm = QTableWidgetItem(qua_mon)
                item_qm.setFlags(item_qm.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.dgvDiem.setItem(row, 11, item_qm)

            self.dgvDiem.resizeColumnsToContents()

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi hiển thị điểm: {str(e)}")


    # =======================================================================
    # 5. TÍNH TOÁN THỐNG KÊ – TÍCH LŨY – XẾP LOẠI
    # =======================================================================
    def cap_nhat_tich_luy(self):
        """Cập nhật thống kê tích lũy."""
        try:
            sql = """
                SELECT mh.MaMon, mh.TenMon, mh.SoTinChi,
                       dkmh.HocKy, dkmh.NamHoc,
                       d.DiemTongKet
                FROM DangKyMonHoc dkmh
                JOIN MonHoc mh ON dkmh.MaMon = mh.MaMon
                LEFT JOIN Diem d ON dkmh.MaSV = d.MaSV AND dkmh.MaMon = d.MaMon
                WHERE dkmh.MaSV = ?
            """
            ds = self.db.fetch_all(sql, (self.ma_sv,))

            # Biến thống kê
            tong_tin_chi = 0
            so_mon_lai = 0
            so_mon_cho_diem = 0
            tong_diem_10 = 0
            tong_diem_4 = 0
            tong_tc_co_diem = 0

            for mon in ds:
                tin_chi = mon[2]
                diem = mon[5]
                tong_tin_chi += tin_chi

                if diem is None:
                    so_mon_cho_diem += 1
                    continue

                diem10 = float(diem)
                diem4 = self.tinh_diem_thang_4(diem)

                tong_diem_10 += diem10 * tin_chi
                tong_diem_4 += diem4 * tin_chi
                tong_tc_co_diem += tin_chi

                if diem10 < 4.0:
                    so_mon_lai += 1

            tbc10 = tong_diem_10 / tong_tc_co_diem if tong_tc_co_diem > 0 else 0
            tbc4 = tong_diem_4 / tong_tc_co_diem if tong_tc_co_diem > 0 else 0
            xep_loai = self.tinh_xep_loai(tbc4) if tong_tc_co_diem > 0 else "Chưa xác định"

            # Cập nhật UI
            self.lblSoTinChi.setText(f"Số tín chỉ đã học: {tong_tin_chi}")
            self.lblSoMonHocLai.setText(f"Số môn học lại: {so_mon_lai}")
            self.lblSoMonChoDiem.setText(f"Số môn chờ điểm: {so_mon_cho_diem}")
            self.lblTBC10.setText(f"TBC thang 10: {tbc10:.2f}")
            self.lblTBC4.setText(f"TBC thang 4: {tbc4:.2f}")
            self.lblXepLoai.setText(f"Xếp loại: {xep_loai}")

        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Lỗi", f"Lỗi khi cập nhật tích lũy: {str(e)}")


    # =======================================================================
    # 6. ĐÓNG CSDL KHI THOÁT
    # =======================================================================
    def closeEvent(self, event):
        try:
            self.db.close()
        except:
            pass
        event.accept()


# =======================================================================
# CHẠY THỬ
# =======================================================================
if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    ma_sv = input("Nhập mã sinh viên để kiểm tra: ")
    window = DiemSinhVien(ma_sv)
    window.show()
    sys.exit(app.exec())
