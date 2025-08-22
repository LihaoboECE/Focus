#!/usr/bin/env python
# -*- coding=utf-8 -*-
import cv2
from metabci.client import Client
import numpy as np
# # """实例化用来接收帧的zmq对象"""
# context = zmq.Context()
# """zmq对象建立TCP链接"""
# footage_socket = context.socket(zmq.PAIR)
# footage_socket.bind('tcp://*:5555')
#
# while True:
#     frame = footage_socket.recv_string() #接收TCP传输过来的一帧视频图像数据
#     img = base64.b64decode(frame) #把数据进行base64解码后储存到内存img变量中
#     npimg = np.frombuffer(img, dtype=np.uint8) #把这段缓存解码成一维数组
#     source = cv2.imdecode(npimg, 1) #将一维数组解码为图像source
#     cv2.imshow("Stream", source) #把图像显示在窗口中
#     cv2.waitKey(1) #延时等待，防止出现窗口无响应
server_host = '192.168.137.101'
recv = Client(server_host=server_host, server_post_port=5555, server_port_range=[5556, 5560])
#recv.post(key='M4', msg='3', buf_size=1, trans_rate=60)
recv.post(key='M5', msg='3', buf_size=20, trans_rate=120)
eeg = []

while True:
    # source = recv.get_data(key='M4')[0]
    # img = cv2.imdecode(source, 1)
    # cv2.imshow("Stream", img)  # 把图像显示在窗口中
    # cv2.waitKey(1) #延时等待，防止出现窗口无响应

    source = recv.get_data(key='M5')
    for i in range(len(source)):
        eeg = eeg + source[i][0]
    print("eeg:", len(eeg), np.array(eeg).shape)

    video = source[0][1]
    img = cv2.imdecode(video, 1)
    cv2.imshow("Stream", img)  # 把图像显示在窗口中
    cv2.waitKey(1) #延时等待，防止出现窗口无响应




