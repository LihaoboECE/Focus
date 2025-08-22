import spidev
import RPi.GPIO as GPIO


# 创建SPI对象
spi = spidev.SpiDev()
# 模拟前端配置
spi.open(0, 1)  # 打开SPI通道0，设备1
spi.mode = 0b01
spi.max_speed_hz = 100000  # 设置SPI通信速率为4MHz
spi.xfer2([0xFE]) #restart
# resp_W = spi.xfer2([0b00100000, 0x01, 0x01, 0b00100000, 0x00])  # 发送3个字节的数据并接收响应
resp_W = spi.xfer2([0b00100000, 0x01, 0b00100000, 0b00000000])  # 发送3个字节的数据并接收响应

#ADC配置
spi.open(0, 0)  # 打开SPI通道0，设备0
spi.max_speed_hz = 4000000  # 设置SPI通信速率为4MHz
spi.mode = 0b11
resp_W = spi.xfer2([0b01011010, 0b00111000, 0b11100000, 0b01010000]) #配置

print(resp_W)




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
    w = spi.xfer2([0b01000001,0x00,0x00,0x00,0x00,0x00,0x00])
    C1 = three_byte_signed_to_decimal(w[1], w[2], w[3]) * 1.2 / (8388.608 * 1.5) / 360 * 1000
    C2 = three_byte_signed_to_decimal(w[4], w[5], w[6]) * 1.2 / (8388.608 * 1.5) / 360 * 1000
    print("C1:",C1, " C2:", C2)



# 监听GPIO引脚的中断事件
GPIO.add_event_detect(6, GPIO.FALLING, callback=button_callback, bouncetime=1)


try:
    while True:
        pass
except KeyboardInterrupt:
    GPIO.cleanup()





# 关闭SPI通道
spi.close()
