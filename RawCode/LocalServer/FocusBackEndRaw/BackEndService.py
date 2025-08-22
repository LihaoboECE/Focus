import time
import numpy as np
import multiprocessing
from FocusBack.device_worker import Device
from FocusBack.server import Server
import pandas as pd
import cv2
import datetime
import os

# multiprocessing.freeze_support()


def record_data(duration_seconds, dict):
    save_folder = './FocusBack/userdata'

    # 创建一个空的DataFrame，用于存储数据
    columns = ['Timestamp']  # 初始列是时间戳
    df = pd.DataFrame(columns=columns)
    lock = multiprocessing.Lock()

    # 开始计时
    start_time = time.time()
    end_time = start_time + duration_seconds
    current_time = start_time
    data_lists = []  # 用于存储每一秒的数据列

    lock.acquire()
    dict['timerexist'] = True
    lock.release()

    while current_time < end_time :
        if not dict['timerexist']:
            return
        # 获取当前时间的时间戳（秒）
        timestamp = int(current_time - start_time)

        # 模拟生成数据（这里用一个简单的列表，你可以根据需要修改）
        data_for_this_second = dict['grade'] + [dict['face']]  # 示例数据：0到9的列表
        lock.acquire()
        dict['time_remain'] = int((timestamp/duration_seconds)*100+0.99)
        lock.release()
        print(duration_seconds - timestamp)

        new_row = {'Timestamp': timestamp}
        df = df._append(new_row, ignore_index=True)
        data_lists.append((timestamp, data_for_this_second))

        # print(f"Time: {timestamp}, Data: {data_for_this_second}")

        # 等待一秒
        time.sleep(1)
        current_time = time.time()

    # 将数据列表保存到DataFrame中（如果需要的话，可以转换为更复杂的结构）
    # 这里我们假设只需要简单存储时间戳和对应的数据列表引用（实际应用中可能不同）
    for timestamp, data in data_lists:
        df.loc[df['Timestamp'] == timestamp, 'Data'] = str(data)  # 存储为字符串，方便查看

    # 如果不需要索引作为列，可以将其设置为行索引
    df.set_index('Timestamp', inplace=True)

    # 保存DataFrame到CSV文件
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)

    df.to_csv(save_folder+'/'+datetime.datetime.now().strftime("_%Y_%m_%d_%H_%M_%S")+'.csv')
    print("Data has been recorded and saved")
    lock.acquire()
    dict['timerexist'] = False
    lock.release()

class MainServer(Server):
    def __init__(self, s_dict, server_host='localhost', server_port_range=[5556, 5560], post_port=5555):
        super().__init__(dict=s_dict, server_host=server_host,server_port_range=server_port_range, post_port=post_port)
        self.encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 50]  # JPEG quality setting (0-100)
        self.send('timerexist', False)

    def user_dataloader(self, key, value):
        if key == 'M4':
            while True:
                frame = self._buffer["video"]
                if type(frame) == np.ndarray:
                    break
            buffer = cv2.imencode('.jpg', frame, self.encode_param)[1]  # Encode the frame
            data = buffer.tobytes()  # Encode the frame as base64
            return ['video'.encode(), data]
        elif key == 'M5':
            if self._buffer['timerexist']:
                data = str(self._buffer['time_remain']).encode("UTF-8")
            elif self._buffer["device_state"] != 'connected':
                data = 'NOD'.encode("UTF-8")
            else:
                data = 'NAN'.encode("UTF-8")
            return ["UTF-8".encode(),data]


    def sub_worker(self, key, value):
        if key == 'M5':
            if not self._buffer['timerexist'] and value.isdigit():
                print(">>>>>starting timer")
                self.process = multiprocessing.Process(target=record_data, args=(int(value), self._buffer,))
                self.process.start()
                print(">>>>>timer started")
            elif self._buffer['timerexist'] and value == 'stop':
                self.send('timerexist', False)
                self.process.join()
                print("stoped")
            elif value == 'connect':
                self.send("connect_device", 'PI')
                while self._buffer["device_state"] != 'connected':
                    time.sleep(1)

                self.send('reg_worker', "EmptyWorker")
                while not self._buffer['reg_worker']:
                    time.sleep(0.5)

                time.sleep(1)
                self.send('reg_worker', "Video")
                while not self._buffer['reg_worker']:
                    time.sleep(0.5)
                time.sleep(1)
                self.send('start_worker', True)



# if __name__ == "__main__":
#
#     print(">>> starting...")
#     s_dict = multiprocessing.Manager().dict()
#     server = MainServer(s_dict=s_dict, server_host='192.168.137.1', server_port_range=[8889, 9010], post_port=8888)
#     device = Device(s_dict)
#     device.start()
#     print(">>> started")
#     # s_dict["connect_device"] = 'PI'
#     # while s_dict["device_state"] != 'connected':
#     #     time.sleep(1)
#     #
#     # s_dict['reg_worker'] = "EmptyWorker"
#     # while not s_dict['reg_worker']:
#     #     time.sleep(0.5)
#     #
#     # time.sleep(1)
#     # s_dict['reg_worker'] = "Video"
#     # while not s_dict['reg_worker']:
#     #     time.sleep(0.5)
#     #
#     # time.sleep(5)
#     # s_dict['start_worker'] = True
#     server.run()


