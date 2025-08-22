import os
import serial
import time
import logging
from datetime import datetime

# ========== 配置区域 ==========
PORT = "COM3"         # 串口号
BAUDRATE = 115200     # 波特率
SEND_INTERVAL = 0.5   # 发送间隔（秒）
LOG_FILE = r"D:\lpf-main\job\10-复现稳控装置卡死\log\串口测试_08-21_16-33.log"  # 日志文件路径，支持通配符
# ============================

def extract_tx_data_from_log(log_path):
    """从日志文件中提取所有发送的数据（[TX] ...）"""
    tx_data = []
    try:
        f = open(log_path, 'r', encoding='utf-8')
        lines = f.readlines()
        f.close()
    except UnicodeDecodeError:
        f = open(log_path, 'r', encoding='gbk')
        lines = f.readlines()
        f.close()
    for line in lines:
        if '[TX]' in line:
            # 例：[TX] 01020304AABBCC (len=7)
            parts = line.split('[TX]')
            if len(parts) > 1:
                hex_part = parts[1].split('(')[0].strip()
                if hex_part:
                    try:
                        tx_data.append(bytes.fromhex(hex_part))
                    except Exception:
                        pass
    return tx_data

def main():
    import glob
    log_files = glob.glob(LOG_FILE)
    if not log_files:
        print(f"未找到日志文件: {LOG_FILE}")
        return
    # 取最新的日志文件
    log_files.sort(key=os.path.getmtime, reverse=True)
    log_path = log_files[0]
    print(f"读取日志: {log_path}")
    tx_data_list = extract_tx_data_from_log(log_path)
    print(f"共提取到 {len(tx_data_list)} 条发送数据")

    try:
        ser = serial.Serial(PORT, BAUDRATE, timeout=1)
        print(f"串口 {PORT} 打开成功，波特率 {BAUDRATE}")
        for idx, data in enumerate(tx_data_list):
            ser.write(data)
            print(f"[{idx+1}/{len(tx_data_list)}] 发送: {data.hex().upper()} (len={len(data)})")
            time.sleep(0.1)  # 先等一会儿再收
            recv_data = ser.read(ser.in_waiting or 1)
            if recv_data:
                print(f"    [RX] {recv_data.hex().upper()} (len={len(recv_data)})")
            time.sleep(SEND_INTERVAL)
        ser.close()
        print("全部数据发送完毕")
    except Exception as e:
        print(f"串口错误: {e}")

if __name__ == "__main__":
    main()
