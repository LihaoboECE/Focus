from pylsl import StreamInfo, StreamOutlet
from metabci.brainflow.workers import ProcessWorker
from multiprocessing import Lock
import numpy as np
from scipy.signal import welch
import cv2 as cv
from scipy import signal
import os
import sys

class EmptyWorker(ProcessWorker):
    '''
    please use Empty worker when there are no decoding task
    '''
    def __init__(self, dict, timeout, worker_name):
        super().__init__(timeout=timeout, name=worker_name)
        self.lock = Lock()
        self._buffer = dict


    def send(self, name, data):
        self.lock.acquire()
        try:
            self._buffer[name] = data
        except:
            print('error')
        finally:
            # 无论如何都要释放锁
            self.lock.release()

    def pre(self):
        self.fs = 250
        self.bi, self.ai = signal.iirnotch(50, 8, self.fs)
        self.bl, self.al = signal.butter(10, 90/(self.fs/2), 'low')
        self.send("grade", None)

    def consume(self, data):
        data = np.array(data)

        try:
            self.buf_data = np.concatenate((self.buf_data, data),axis=0)
        except:
            self.buf_data = data

        if self.buf_data.shape[0] >= 1000:
            self.buf_data = self.buf_data[-1000:]

        data = self.buf_data

        for i in range(data.shape[1]):
            data[:,i] = signal.filtfilt(self.bi, self.ai, data[:,i])
            data[:,i] = signal.filtfilt(self.bl, self.al, data[:,i])

        # 计算频谱
        delta_power = []
        theta_power = []
        alpha_power = []
        beta_power = []
        gamma_power = []

        for i in range(data.shape[1]):
            frequencies, power = welch(data[:,i], self.fs)
            # 提取频段数据
            delta_power.append(np.sum(power[(frequencies >= 0.5) & (frequencies < 4)]))
            theta_power.append(np.sum(power[(frequencies >= 4) & (frequencies < 8)]))
            alpha_power.append(np.sum(power[(frequencies >= 8) & (frequencies < 13)]))
            beta_power.append(np.sum(power[(frequencies >= 13) & (frequencies < 30)]))
            gamma_power.append(np.sum(power[(frequencies >= 30) & (frequencies < 47)]))

        delta_power = sum(delta_power)/(len(delta_power)*self.fs)
        theta_power = sum(theta_power)/(len(theta_power)*self.fs)
        alpha_power = sum(alpha_power)/(len(alpha_power)*self.fs)
        beta_power = sum(beta_power)/(len(beta_power)*self.fs)
        gamma_power = sum(gamma_power)/(len(gamma_power)*self.fs)
        # grade = beta_power+gamma_power-theta_power-alpha_power
        grade = (beta_power/(alpha_power+theta_power))*100

        self.send('grade', [delta_power,theta_power,alpha_power,beta_power,gamma_power,grade])


    def post(self):
        pass

class Video(ProcessWorker):
    '''
    please use Empty worker when there are no decoding task
    '''
    def __init__(self, dict, timeout, worker_name):
        super().__init__(timeout=timeout, name=worker_name)
        self.lock = Lock()
        self._buffer = dict

    def send(self, name, data):
        self.lock.acquire()
        try:
            self._buffer[name] = data
        except:
            print('error')
        finally:
            # 无论如何都要释放锁
            self.lock.release()

    def visualize(self, image, faces):
        output = image.copy()
        for idx, face in enumerate(faces):
            coords = face[:-1].astype(np.int32)
            # Draw face bounding box
            cv.rectangle(output, (coords[0], coords[1]), (coords[0] + coords[2], coords[1] + coords[3]), (0, 255, 0), 2)
            # Draw landmarks
            cv.circle(output, (coords[4], coords[5]), 2, (255, 0, 0), 2)
            cv.circle(output, (coords[6], coords[7]), 2, (0, 0, 255), 2)
            cv.circle(output, (coords[8], coords[9]), 2, (0, 255, 0), 2)
            cv.circle(output, (coords[10], coords[11]), 2, (255, 0, 255), 2)
            cv.circle(output, (coords[12], coords[13]), 2, (0, 255, 255), 2)
            # Put score
            cv.putText(output, '{:.4f}'.format(face[-1]), (coords[0], coords[1] + 15), cv.FONT_HERSHEY_SIMPLEX, 0.5,
                       (0, 255, 0))
        return output

    def pre(self):
        self.send("video", None)
        self.send("face", False)

        # 获取打包后的路径
        if hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))

        # 构造 ONNX 文件路径
        #onnx_file_path = os.path.join(base_path, "FocusBack", "face_detection_yunet_2022mar.onnx") #在打包成exe时候需要用这个地址
        onnx_file_path = os.path.join(base_path, "face_detection_yunet_2022mar.onnx")

        # 检查文件是否存在
        if not os.path.exists(onnx_file_path):
            raise FileNotFoundError(f"ONNX file not found at {onnx_file_path}")

        # model = './FocusBack/face_detection_yunet_2022mar.onnx'
        model = onnx_file_path

        score_threshold = 0.85
        nms_threshold = 0.3
        backend = cv.dnn.DNN_BACKEND_DEFAULT
        target = cv.dnn.DNN_TARGET_CPU

        # Instantiate yunet
        self.yunet = cv.FaceDetectorYN.create(
            model=model,
            config='',
            input_size=(320, 320),
            score_threshold=score_threshold,
            nms_threshold=nms_threshold,
            top_k=5000,
            backend_id=backend,
            target_id=target
        )
        self.yunet.setInputSize((640, 480))

    def consume(self, data):
        data = cv.imdecode(data, 1)
        _, faces = self.yunet.detect(data)  # faces: None, or nx15 np.array
        if type(faces) == np.ndarray:
            vis_image = self.visualize(data, faces)
            re = 1
        else:
            vis_image = data
            re = 0
        self.send('video', vis_image)
        self.send('face', re)

    def post(self):
        pass

