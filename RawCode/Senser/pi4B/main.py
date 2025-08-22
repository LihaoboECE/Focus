# #!/usr/bin/env python
# # -*- coding=utf-8 -*-
#
import cv2
import zmq
import base64
import time
from server import Server
import numpy as np
import spidev
import RPi.GPIO as GPIO
from collections import deque

# IP = '192.168.137.1'  # 视频接受端的IP地址
#
# camera = cv2.VideoCapture(0)  # Initialize the camera (0 for the default camera)
# context = zmq.Context()
# footage_socket = context.socket(zmq.PAIR)
# footage_socket.connect('tcp://%s:5555' % IP)
# print(IP)
#
# frame_rate = 25
# encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 50]  # JPEG quality setting (0-100)
#
# while True:
#     ret, frame = camera.read()  # Read a frame from the camera
#     if not ret:
#         break
#     encoded, buffer = cv2.imencode('.jpg', frame, encode_param)  # Encode the frame
#     jpg_as_text = base64.b64encode(buffer)  # Encode the frame as base64
#     footage_socket.send(jpg_as_text)  # Send the encoded frame to the receiving end
#     time.sleep(1/frame_rate)
class RingBuffer(deque):
    def __init__(self, size=1024):
        super(RingBuffer, self).__init__(maxlen=size)
        self.max_size = size

    def isfull(self):
        return len(self) == self.max_size

    def get_all(self):
        return list(self)


class EEG_Video(Server):

    def __init__(self, server_host='localhost', server_port_range=[5556, 5560], post_port=5555):
        super().__init__(dict=None, server_host=server_host,server_port_range=server_port_range, post_port=post_port)
        self.camera = cv2.VideoCapture(0)  # Initialize the camera (0 for the default camera)
        self.encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 50]  # JPEG quality setting (0-100)

    def user_dataloader(self, key, value):
        if key == 'M4':
            while True:
                ret, frame = self.camera.read()  # Read a frame from the camera
                if ret:
                    break
            encoded, buffer = cv2.imencode('.jpg', frame, self.encode_param)  # Encode the frame
            data = buffer.tobytes()  # Encode the frame as base64
            return ['video'.encode(), data]
        # if key == 'M5':
        #     while True:
        #         if eeg_buf.isfull():
        #             data = np.array(eeg_buf.get_all()).tobytes()
        #             print(np.shape(np.array(eeg_buf.get_all())))
        #             eeg_buf.clear()
        #             break
        #     return ["eeg".encode(), data]
        if key == 'M5':
            while True:
                if eeg_buf.isfull():
                    eeg = np.array(eeg_buf.get_all()).tobytes()
                    eeg_buf.clear()
                    break
            while True:
                ret, frame = self.camera.read()  # Read a frame from the camera
                if ret:
                    break
            encoded, buffer = cv2.imencode('.jpg', frame, self.encode_param)  # Encode the frame
            video = buffer.tobytes()  # Encode the frame as base64
            return ["eegvideo".encode()]+[eeg, video]



if __name__ == '__main__':
    size = 10
    # eeg_buf = RingBuffer(125)
    eeg_buf = RingBuffer(size)
    pre_buf = []

    # 创建SPI对象
    spi = spidev.SpiDev()
    # 模拟前端配置
    spi.open(0, 1)  # 打开SPI通道0，设备1
    spi.mode = 0b01
    spi.max_speed_hz = 100000  # 设置SPI通信速率为4MHz
    spi.xfer2([0xFE])  # restart
    # resp_W = spi.xfer2([0b00100000, 0x01, 0x01, 0b00100000, 0x00])  # 发送3个字节的数据并接收响应
    resp_W = spi.xfer2([0b00100000, 0x01, 0b00110100, 0b00010100])  # 发送3个字节的数据并接收响应

    # ADC配置
    spi.open(0, 0)  # 打开SPI通道0，设备0
    spi.max_speed_hz = 4000000  # 设置SPI通信速率为4MHz
    spi.mode = 0b11
    spi.xfer2([0b01011010, 0b00111000, 0b11100000, 0b01010000])  # 配置

    GPIO.setmode(GPIO.BCM)
    GPIO.setup(6, GPIO.IN, pull_up_down=GPIO.PUD_UP)



    def three_byte_signed_to_decimal(byte1, byte2, byte3):
        # 将有符号数转换为无符号数
        value = (byte1 << 16) | (byte2 << 8) | byte3
        # 检查最高位是否为1，如果是，则为负数
        if value & 0x800000:
            value = value - 0x1000000
        return value


    def button_callback(channel):
        global pre_buf
        w = spi.xfer2([0b01000001, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
        C1 = three_byte_signed_to_decimal(w[1], w[2], w[3]) * 1.2 / (8388.608 * 1.5) / 720 * 1000
        C2 = three_byte_signed_to_decimal(w[4], w[5], w[6]) * 1.2 / (8388.608 * 1.5) / 720 * 1000
        if not eeg_buf.isfull():
            if len(pre_buf):
                for data in pre_buf:
                    eeg_buf.append(data)
                pre_buf.clear()
            eeg_buf.append([C1, C2])
        else:
            pre_buf.append([C1, C2])
            if len(pre_buf) >= size:
                pre_buf = pre_buf[-1*size:]
            # print(len(pre_buf))


    # 监听GPIO引脚的中断事件
    GPIO.add_event_detect(6, GPIO.FALLING, callback=button_callback, bouncetime=1)

    s = EEG_Video(server_host='192.168.137.101', server_port_range=[5556, 5560], post_port=5555)
    s.run()




