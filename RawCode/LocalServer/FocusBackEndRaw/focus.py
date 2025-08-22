import time
import numpy as np
import multiprocessing
from FocusBack.device_worker import Device
from BackEndService import MainServer
import socket

multiprocessing.freeze_support()


if __name__ == "__main__":

    print(">>> starting...")
    s_dict = multiprocessing.Manager().dict()

    ip = socket.gethostbyname(socket.gethostname())
    server_host = input("Server IP (Def:"+ip+'): ') or ip
    server_port_range = eval(input("Server Port Range (Def:[8889,9010]): ") or '[8889, 9010]')
    post_port = eval(input("Server Post Request Port (Def:8888): ") or '8888')
    device_ip = input("Device IP (Def:192.168.137.97): ") or "192.168.137.97"
    device_port = eval(input("Device Port (Def:5555): ") or '5555')
    device_port_range = eval(input("Device Port Range (Def:[5556,5560]): ") or '[5556,5560]')


    server = MainServer(s_dict=s_dict, server_host=server_host, server_port_range=server_port_range, post_port=post_port)
    device = Device(s_dict)
    device.start()
    device.send_hyper('amplifier', device_address=(device_ip, device_port), server_port_range=device_port_range, dict=s_dict)

    print(">>> started")
    server.run()


