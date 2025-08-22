欢迎来到focus！

系统包括cloud、Localserver、senser三部分,
Cloud、LocalServer 可以部署在不同计算机，senser部署在树莓派


运行方法：

   1. 树莓派运行方法见默认系统盘使用.txt or pi5系统盘制作_配置_使用.txt

   2. LocalServer:
         运行方法：
            进入文件夹RawCode/Cloud/LocalServer/FocusBackEnd/
            双击focus.exe
            根据提示输入ip地址，server_host为本机ip地址，sensor_host为树莓派ip地址

   3. Cloud:
         (1)IP地址预设更改：
            打开RawCode/Cloud/Web2/config.txt
            更改server_host等号后ip地址为本机ip地址
            更改sensor_host等号后ip地址为树莓派ip地址
            (其他建议不要更改，如若更改，请在LocalServer中使用相同配置)
         (2)环境配置：
            使用 RawCode/Cloud/Web2/requirements.txt 配置环境: pip install -r requirements.txt
            先进行步骤3，运行程序，若出现报错，根据报错添加包
            在终端使用pip install name
         (3)运行：
            进入文件夹RawCode/Cloud/Web2/
            在该文件夹中打开终端
            终端输入 streamlit run MU2.py

