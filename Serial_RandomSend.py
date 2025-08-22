import os
import serial
import time
import random
import logging

from datetime import datetime

# ========= 配置区域 =========
PORT = "COM3"         # 串口号
BAUDRATE = 115200     # 波特率
TEST_DURATION = 600    # 总测试时长（秒），10分钟
SEND_INTERVAL = 0.5   # 发送间隔（秒）
LOG_INTERVAL = 10     # 日志分段时间（秒）
# ==========================

# ========= 指定日志目录 =========
log_dir = r"D:\lpf-main\job\10-复现稳控装置卡死\log"
os.makedirs(log_dir, exist_ok=True)  # 不存在则创建

# 当前时间生成文件名，格式 串口测试_MM-DD_HH-MM.log
log_filename = "串口测试_" + datetime.now().strftime("%m-%d_%H-%M") + ".log"
log_path = os.path.join(log_dir, log_filename)

# ========= 配置日志记录 =========
logging.basicConfig(
    filename=log_path,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%m-%d %H:%M:%S"  # 日志里显示月-日 时:分:秒
)


logging.info(f"日志文件创建成功: {log_path}")

def random_bytes(length=8):
    """生成指定长度的随机字节序列"""
    return bytes(random.getrandbits(8) for _ in range(length))

def main():
    try:
        ser = serial.Serial(PORT, BAUDRATE, timeout=1)
        logging.info(f"串口 {PORT} 打开成功，波特率 {BAUDRATE}")

        start_time = time.time()
        last_log_time = start_time
        test_count = 0

        while (time.time() - start_time) < TEST_DURATION:
            now = time.time()

            # 每隔 LOG_INTERVAL 秒，插入日志分隔符
            if now - last_log_time >= LOG_INTERVAL:
                logging.info("")  # 输出空行
                logging.info("======== 分段日志，时间点: %s ========" % time.strftime("%Y-%m-%d %H:%M:%S"))
                print(f"[{time.strftime('%H:%M:%S')}] 程序运行中...")
                last_log_time = now

            # 生成随机数据并发送
            data = random_bytes(random.randint(0, 100))
            ser.write(data)
            logging.info(f"[TX] {data.hex().upper()} (len={len(data)})")
            test_count += 1
            

            # 接收（只打印，不写日志）
            time.sleep(0.1)
            recv_data = ser.read(ser.in_waiting or 1)  # 读缓冲里所有数据
            if recv_data:
                print(f"[RX] {recv_data.hex().upper()} (len={len(recv_data)})")

            time.sleep(SEND_INTERVAL)

        # 测试结束，打印总发送数据量
        logging.info(f"测试结束，总共发送 {test_count} 组数据")
        ser.close()

    except Exception as e:
        logging.error(f"串口错误: {e}")
        print("发生错误，请检查串口设置！")

if __name__ == "__main__":
    main()
