#!/usr/bin/env python
# -*- coding=utf-8 -*-
from metabci.client import Client
import numpy as np
import matplotlib.pyplot as plt
import time
from scipy import signal
from scipy.signal import welch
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
import pickle
import os

server_host = '192.168.137.97'
# server_host = '192.168.137.1'
recv = Client(server_host=server_host, server_post_port=5555, server_port_range=[5556, 5560])
# recv = Client(server_host=server_host, server_port_range=[8889, 9010], server_post_port=8888)
recv.post(key='M6', msg='3', buf_size=1, trans_rate=1000)
last_time = time.time()
# recv.post(key='M3', msg='grade', buf_size=1, trans_rate=120)

eeg = [[0,0] for i in range(1000)]

plt.ion()  # 开启交互模式
fig, ax = plt.subplots()
line, = ax.plot(np.array(eeg)[:, 0])

while True:

    if time.time()-last_time >= 5:
        recv.post(key='M6', msg='3', buf_size=1, trans_rate=1000)
        last_time = time.time()
    source = recv.get_data(key='M6')
    for i in range(len(source)):
        eeg = eeg + source[i]

    if np.array(eeg).shape[0] >= 1000:
        eeg = np.array(eeg)[-1000:, :].tolist()
        # print("eeg:", len(eeg), np.array(eeg).shape)

    data = np.array(eeg)[:,0]

    # # 生成一个1000Hz的信号
    fs = 250
    b, a = signal.iirnotch(50, 8, fs)
    data = signal.filtfilt(b, a, data)
    # #
    # # # 设计一个100Hz的低通滤波器
    b, a = signal.butter(8, 90/(fs/2), 'low')
    data = signal.filtfilt(b, a, data)

    # nfft = 1000
    # [power, frequencies] = plt.psd(data,  # 随机信号
    #                      NFFT=nfft,  # 每个窗的长度
    #                      Fs=fs,  # 采样频率
    #                      detrend='mean',  # 去掉均值
    #                      window=np.hanning(nfft),  # 加汉尼窗
    #                      noverlap=int(nfft * 3 / 4),  # 每个窗重叠75%的数据
    #                      sides='twosided')  # 求双边谱

    # frequencies, power = welch(data, fs)
    #
    # print(np.sum(power[(frequencies >= 8) & (frequencies < 13)]))
    # if time:
    #     line, = ax.plot(frequencies, power)
    #     i=0
    #
    # line.set_ydata(power)
    # # ax.set_ylim([0, 300])
    # plt.draw()
    # plt.pause(0.001)


    line.set_ydata(data)
    ax.set_ylim([-500,500])
    plt.draw()
    plt.pause(0.0001)

    # img = cv2.imdecode(source[0][1], 1) #将一维数组解码为图像source
    # cv2.imshow("stream", img)  # 把图像显示在窗口中
    # cv2.waitKey(1) #延时等待，防止出现窗口无响应






