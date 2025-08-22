import time
import zmq
from multiprocessing import Process, Lock
import ast
from concurrent.futures import ThreadPoolExecutor
import random
import os

class Server(Process):
    METHOD = {'M1', 'M2', 'M3', 'M4', 'M5', 'M6',
              'P1', 'P2', 'P2'}

    def __init__(self, dict, server_host='localhost', server_port_range=[5556, 5560], post_port=5555):
        Process.__init__(self)


        # Basic initiation
        self.lock = Lock()
        self._buffer = dict

        self.host = server_host
        self.post_port = post_port
        self.port_pool = [port for port in range(server_port_range[0], server_port_range[1] + 1)]
        self.pool = ThreadPoolExecutor(max_workers=len(self.port_pool))

        self.init_timeout = 120 #second
        self.timeout = {}
        self.port_map = {}

        self.data_folder_path = "./FocusBack/userdata"

        self.context = zmq.Context()
        print("Post Port:", self.post_port, " Available ports:", self.port_pool)

    def send(self, name, data):
        self.lock.acquire()
        try:
            self._buffer[name] = data
        except:
            print('error')
        finally:
            # 无论如何都要释放锁
            self.lock.release()

    def sub_worker(self, key, value):
        pass

    def timeout_init(self, key):
        if key == 'M5' or key == 'M2':
            self.timeout[key] = 5
        else:
            # self.timeout[key] = self.init_timeout
            self.timeout[key] = 60


    def worker(self, key, value):
        self.sub_worker(key, value)
        self.timeout_init(key)
        if key not in self.port_map.keys():
            port = random.choice(self.port_pool)
            self.port_pool.remove(port)
            self.port_map[key] = port
            print("using Port:", port, " Available ports:", self.port_pool)
            self.sub_sender(port, key, value)
        return str({self.port_map[key]}).encode("UTF-8")

    def sub_sender(self, port, key, value):
        if key=='M4': #用于为不同照重要级别的key设置send rate
            send_rate = 500
        elif key=='M3':
            send_rate = 500
        elif key=='M5':
            send_rate = 0.5
        elif key=='M2':
            send_rate = 0.5
        else:
            send_rate = 400
        # Start handling requests in a separate thread
        print("start Thread: ", key)
        if key == 'M6':
            self.pool.submit(self.cvs_sendrequest, port, key)
        else:
            self.pool.submit(self.handle_request, key, value, port, send_rate)


    def user_dataloader(self, key, value):
        return "UTF-8".encode(), "NAN".encode()

    def data_loader(self, key, value):
        try:
            if key == 'M1':
                data = str(self._buffer[value]).encode("UTF-8")
                type = "UTF-8".encode()
                msg = [type, data]
            elif key == 'M2':
                data = str(self._buffer[value]).encode("UTF-8")
                type = "UTF-8".encode()
                msg = [type, data]
            elif key == 'M3':
                data = str(self._buffer[value]).encode("UTF-8")
                type = "UTF-8".encode()
                msg = [type, data]
            else:
                msg = self.user_dataloader(key, value)
        except Exception as ex:
            print("error:", ex)
            type, data = "UTF-8".encode(), "NAN".encode()
            msg = [type, data]
        return msg

    def handle_request(self, key, value, port, send_rate):
        socket_s = self.context.socket(zmq.PUSH)
        socket_s.bind(f"tcp://{self.host}:{port}")
        print(f"Server started on tcp://{self.host}:{port}")
        while self.timeout[key] > 0:
            try:
                msg = self.data_loader(key, value)
                socket_s.send_multipart(msg)
                time.sleep(1/send_rate)
                self.timeout[key] -= 1/send_rate
            except zmq.ZMQError or zmq.error.Again as e:
                break  # Socket was terminated
        self.port_pool.append(port)
        del self.port_map[key]
        socket_s.close()
        print("Break Thread: ", key)

    def cvs_sendrequest(self, port, key):
        socket_s = self.context.socket(zmq.PUSH)
        socket_s.bind(f"tcp://{self.host}:{port}")
        print(f"Server started on tcp://{self.host}:{port}")

        file_list = os.listdir(self.data_folder_path)
        socket_s.send_string(str(len(file_list)))
        # 遍历文件夹中的所有.csv文件
        for file_name in file_list:
            if file_name.endswith(".csv"):
                file_path = os.path.join(self.data_folder_path, file_name)
                socket_s.send_string(file_name)
                # 读取文件内容并发送
                with open(file_path, "rb") as file:
                    content = file.read()
                    socket_s.send(content)
                    print(f"Sent file: {file_name}")
        self.port_pool.append(port)
        del self.port_map[key]
        socket_s.close()
        print("Break Thread: ", key)

    def run(self):
        post_socket = self.context.socket(zmq.REP)
        post_socket.bind(f"tcp://{self.host}:{self.post_port}")
        post_socket.setsockopt(zmq.RCVTIMEO, 100)
        while True:
            try:
                # Receive message parts
                message = post_socket.recv().decode('UTF-8',)
                msg = ast.literal_eval(message)
                # Extract key and value from the body
                value = msg.difference(self.METHOD).pop()
                key = msg.intersection(self.METHOD).pop()
                print(">>> KEY:", key, ' DATA: ', value)

                # Process the request
                data = self.worker(key, value)
                # Send the response back
                post_socket.send(data)

            except zmq.ZMQError or zmq.error.Again as e:
                if e.errno == zmq.ETERM:
                    break  # Socket was terminated
            finally:
                time.sleep(1)


if __name__ == '__main__':
    # server_host = input("请输入服务端Host:")
    # server_port = int(input("请输入服务端port:"))
    # create_server_socket(server_host, server_port)
    a = {"key":"value"}
    s = Server(dict=a, server_host='localhost', server_port_range=[5556, 5560], post_port=5555)
    s.start()