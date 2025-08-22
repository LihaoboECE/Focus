import spidev

_250HZ = [0b01011010, 0b00111000, 0b11100000, 0b01010000]
_100HZ = [0b01011010, 0b00111000, 0b10100000, 0b01010000]
_G_360 = [0b00100000, 0x01, 0b00100000, 0b00000000]

ADC_SETTING = _250HZ
AEF_SETTING = _G_360

def _init():
    # 创建SPI对象
    spi = spidev.SpiDev()
    # 模拟前端配置
    spi.open(0, 1)  # 打开SPI通道0，设备1

    for _ in range(10):
        print("trying time: ", _)
        spi.mode = 0b01
        spi.max_speed_hz = 50000
        spi.xfer2([0xFE])  # restart
        resp_W = spi.xfer2(bytes(AEF_SETTING))  # 发送3个字节的数据并接收响应
        if spi.xfer2([0b00010000, 0x01, 0x00, 0x00])[2:] == AEF_SETTING[2:]:
            print("AFE setting complete")
            break

    # ADC配置
    spi.open(0, 0)  # 打开SPI通道0，设备0
    for _ in range(10):
        print("trying time: ", _)
        spi.max_speed_hz = 400000  # 设置SPI通信速率为4MHz
        spi.mode = 0b11
        spi.xfer2(bytes(ADC_SETTING))  # 配置
        print(bytes(ADC_SETTING))
        if spi.xfer2([0b01011011, 0x00, 0x00, 0x00])[1:] == ADC_SETTING[1:]:
            print("ADC setting complete")
            break

