
import socket
import time
import threading
from concurrent.futures import ThreadPoolExecutor

from multiprocessing import Process, Manager
from collections import deque
import json
import random
import cv2
import base64
import zmq
import ast
import eventlet#导入eventlet
import numpy as np
eventlet.monkey_patch()#引入patch


class RingBuffer(deque):
    def __init__(self, size=1024):
        super(RingBuffer, self).__init__(maxlen=size)
        self.max_size = size

    def isfull(self):
        return len(self) == self.max_size

    def get_all(self):
        return list(self)

    def loader(self, msg):
        data_type = msg[0].decode()
        data = msg[1]
        if data_type == 'eeg':
            super(RingBuffer, self).append(np.array(np.frombuffer(data, dtype=float).reshape(3, 1000)))
        elif data_type == "UTF-8":
            super(RingBuffer, self).append(data.decode("UTF-8"))
        elif data_type == 'video':
            # img = np.array(np.frombuffer(data, dtype=float))
            # img = base64.b64decode(data)
            # npimg = np.frombuffer(img, dtype=np.uni8) #把这段缓存解码成一维数组
            # source = cv2.imdecode(img, 1) #将一维数组解码为图像source
            super(RingBuffer, self).append(np.array(np.frombuffer(data, dtype=np.uint8)))

class Client:

    def __init__(self, base_host='localhost', server_host='localhost', server_post_port=5555, server_port_range=[5556, 5560]):
        self.host = server_host
        self.base = base_host
        self.port_pool = [port for port in range(server_port_range[0], server_port_range[1]+1)]
        self.data_buf = {}
        self.pool = ThreadPoolExecutor(max_workers=len(self.port_pool))

        self.context = zmq.Context()
        self.post_socket = self.context.socket(zmq.REQ)
        self.post_socket.connect("tcp://"+str(self.host)+":"+str(server_post_port))

        self.exist = {}

    def create_client(self, key, port, trans_rate):
        socket_client = self.context.socket(zmq.PULL)
        print(self.host, port)
        # socket_client.bind("tcp://"+str(self.host)+":"+str(port))
        socket_client.bind("tcp://" + str(self.base) + ":" + str(port))
        print("start on:", port)
        while self.exist[key]:
            # 接收服务端的数据
            msg = socket_client.recv_multipart()
            self.data_buf[key].loader(msg)
            time.sleep(1/trans_rate)

        socket_client.close()
        del self.exist[key]
        self.data_buf[key].clear()
        self.port_pool.append(port)
        del self.data_buf[key]


    def post(self, key, msg, buf_size=10, trans_rate=60):
        self.post_socket.send(str({key, msg}).encode("UTF-8"))
        response_port = self.post_socket.recv().decode('UTF-8')
        response_port = ast.literal_eval(response_port).pop()
        print(response_port)
        if response_port in self.port_pool:
            self.data_buf[key] = RingBuffer(buf_size)
            self.port_pool.remove(response_port)
            self.exist[key] = True
            self.pool.submit(self.create_client, key, response_port, trans_rate)

    def close(self, key):
        self.exist[key] = False

    def get_data(self, key):
        with eventlet.Timeout(10, False):
            while True:
                try:
                    buf = self.data_buf[key]
                    if len(buf):
                        return buf.get_all()
                except:
                    # print(f'Thread pool size: {self.pool._max_workers}')
                    # print(f'Number of active threads: {len(self.pool._threads)}')
                    # print(f'Number of pending tasks: {self.pool._work_queue.qsize()}')
                    # print("waiting")
                    pass
                finally:
                    time.sleep(0.1)



if __name__ == '__main__':
    recv = Client(server_host='localhost', server_post_port=5555, server_port_range=[5556, 5560])
    # for i in range(10):
    #     recv.post(key='M1', msg='start'+str(i))
    # print(recv.get_data('M1'))
    recv.post(key='M2', msg='3')
    i=0
    while i<10:
        raw_eeg = recv.get_data(key='M2')
        # print("type", type(raw_eeg))
        print("size", len(raw_eeg), np.shape(raw_eeg[-1]))
        # recv.post(key='M1', msg='connect_device', buf_size=1)
        # print(recv.get_data(key='M1'))
        i = i+1
        recv.post(key='M2', msg='3')
    recv.close(key='M2')
