import os
import sqlite3
from datetime import datetime
import pandas as pd


def setup_database():
    """Hàm khởi tạo Database SQLite mô phỏng hệ thống lưu trữ dữ liệu"""
    conn = sqlite3.connect("system_data.db")
    cursor = conn.cursor()

    # Tạo bảng lưu trữ thông tin dữ liệu nếu chưa có
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transaction_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            item_name TEXT,
            weight_ton REAL,
            fee INTEGER,
            status TEXT
        )
    """
    )

    # Thêm dữ liệu mẫu nếu bảng đang trống để chạy thử nghiệm
    cursor.execute("SELECT COUNT(*) FROM transaction_logs")
    if cursor.fetchone()[0] == 0:
        sample_data = [
            ("2026-06-01 08:30:00", "Vật liệu xây dựng A", 45.5, 150000, "Đã hoàn thành"),
            ("2026-06-01 09:15:00", "Nông sản xuất khẩu", 22.1, 100000, "Đã hoàn thành"),
            ("2026-06-02 14:20:00", "Thép cuộn công nghiệp", 85.0, 300000, "Đã hoàn thành"),
            ("2026-06-03 10:05:00", "Vật liệu xây dựng B", 120.5, 450000, "Đã hoàn thành"),
            ("2026-06-04 16:45:00", "Hàng hóa tổng hợp", 15.2, 100000, "Đang xử lý"),
        ]
        cursor.executemany(
            "INSERT INTO transaction_logs (timestamp, item_name, weight_ton, fee, status) VALUES (?, ?, ?, ?, ?)",
            sample_data,
        )
        conn.commit()

    conn.close()


def export_report_to_excel():
    """Hàm tự động trích xuất dữ liệu, tính toán và xuất file Excel báo cáo"""
    print("=== [HỆ THỐNG TỰ ĐỘNG HÓA] Bắt đầu quét dữ liệu... ===")

    # 1. Kết nối DB và đọc dữ liệu bằng Pandas
    conn = sqlite3.connect("system_data.db")
    query = "SELECT * FROM transaction_logs WHERE status = 'Đã hoàn thành'"
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("[Thông báo] Không có dữ liệu mới thỏa mãn điều kiện.")
        return

    # 2. Xử lý và tính toán tối ưu dữ liệu (Data Processing)
    # Tính tổng doanh thu và tổng khối lượng trực tiếp bằng code
    total_weight = df["weight_ton"].sum()
    total_revenue = df["fee"].sum()

    print(f"-> Phát hiện {len(df)} bản ghi hợp lệ.")
    print(f"-> Tổng khối lượng đã xử lý: {total_weight} tấn.")
    print(f"-> Tổng doanh thu tính toán: {total_revenue:,} VND.")

    # 3. Định dạng và xuất file báo cáo tự động
    current_date = datetime.now().strftime("%Y%m%d")
    report_filename = f"Bao_Cao_He_Thong_{current_date}.xlsx"

    # Tạo một thư mục chứa báo cáo riêng cho chuyên nghiệp
    os.makedirs("exports", exist_ok=True)
    report_path = os.path.join("exports", report_filename)

    # Xuất dữ liệu ra Excel
    df.to_excel(report_path, index=False, sheet_name="Báo Cáo Chi Tiết")

    print(f"=== [THÀNH CÔNG] File báo cáo đã được xuất tự động tại: {report_path} ===")


if __name__ == "__main__":
    # Chạy quy trình tự động hóa
    setup_database()
    export_report_to_excel()