import time
from concurrent.futures import ThreadPoolExecutor
from collections import deque
import zmq
import ast
import numpy as np
import os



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
        if data_type == 'eeg':
            data = msg[1]
            eeg_data = np.frombuffer(data, dtype=float)
            super(RingBuffer, self).append(eeg_data.reshape(int(eeg_data.shape[0]/2), 2).tolist())

            # fixed size
            # super(RingBuffer, self).append(np.frombuffer(data, dtype=float).reshape(100, 2).tolist())

        elif data_type == "UTF-8":
            data = msg[1]
            super(RingBuffer, self).append(data.decode("UTF-8"))
        elif data_type == 'video':
            data = msg[1]
            super(RingBuffer, self).append(np.array(np.frombuffer(data, dtype=np.uint8)))
        elif data_type == 'eegvideo':

            data = msg[1]
            eeg_data = np.frombuffer(data, dtype=float)
            eeg = eeg_data.reshape(int(eeg_data.shape[0] / 2), 2).tolist()
            video = np.array(np.frombuffer(msg[2], dtype=np.uint8))

            # eeg, video = np.frombuffer(msg[1], dtype=float).reshape(100, 2).tolist(), np.array(np.frombuffer(msg[2], dtype=np.uint8))
            super(RingBuffer, self).append([eeg, video])

class Client:
    def __init__(self,  server_host='localhost', server_post_port=5555, server_port_range=[5556, 5560], save_foldar='./'):
        self.host = server_host
        self.server_post_port = server_post_port
        self.port_pool = [port for port in range(server_port_range[0], server_port_range[1]+1)]
        self.data_buf = {}
        self.pool = ThreadPoolExecutor(max_workers=len(self.port_pool))

        self.context = zmq.Context()
        self.post_socket = self.context.socket(zmq.REQ)
        self.post_socket.connect("tcp://"+str(self.host)+":"+str(server_post_port))

        # 指定保存文件的文件夹路径
        # self.save_folder = "./recvdata"
        self.save_folder = save_foldar

        self.exist = {}

    def create_client(self, key, port, trans_rate):
        socket_client = self.context.socket(zmq.PULL)
        print(self.host, port)
        socket_client.connect("tcp://"+str(self.host)+":"+str(port))
        # socket_client.connect("tcp://" + str(self.host) + ":" + str(port))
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

    def csv_recvclient(self, key, port):
        socket_client = self.context.socket(zmq.PULL)
        print(self.host, port)
        socket_client.connect("tcp://" + str(self.host) + ":" + str(port))
        print("start on:", port)

        if not os.path.exists(self.save_folder):
            os.makedirs(self.save_folder)


        num_files = int(socket_client.recv_string())
        # 接收文件并保存成与原文件名一样的csv文件
        for _ in range(num_files):
            # 获取原文件名
            file_name = socket_client.recv_string()
            file_path = os.path.join(self.save_folder, file_name)
            print(file_name)

            content = socket_client.recv()

            # 写入文件内容
            with open(file_path, "wb") as file:
                file.write(content)
                print(f"Saved file: {file_name}")

        socket_client.close()
        self.port_pool.append(port)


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

    def get_csvdata(self):
        key = "M6"
        self.post_socket.send(str({key, 'NAN'}).encode("UTF-8"))
        response_port = self.post_socket.recv().decode('UTF-8')
        response_port = ast.literal_eval(response_port).pop()
        print(response_port)
        if response_port in self.port_pool:
            self.port_pool.remove(response_port)
            self.csv_recvclient(key, response_port)


    def close(self, key):
        self.exist[key] = False

    def get_data(self, key, timeout=None):
        if not timeout:
            while True:
                try:
                    buf = self.data_buf[key]
                    if len(buf):
                        data = buf.get_all()
                        buf.clear()
                        return data
                except:
                    pass
        else:
            start_time = time.time()
            while time.time()-start_time <= timeout:
                try:
                    buf = self.data_buf[key]
                    if len(buf):
                        data = buf.get_all()
                        buf.clear()
                        return data
                except:

                    # print(f'Thread pool size: {self.pool._max_workers}')
                    # print(f'Number of active threads: {len(self.pool._threads)}')
                    # print(f'Number of pending tasks: {self.pool._work_queue.qsize()}')
                    # print("waiting")
                    pass
                # finally:
                     # time.sleep(0.0001)
            return False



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
