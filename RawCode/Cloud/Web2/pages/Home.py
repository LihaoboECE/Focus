import streamlit as st
import time
import base64

#Fix Import client
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

#PI Image
from client import Client



st.set_page_config(layout="centered")


# server_host = '192.168.137.1'
# recv = Client(server_host=server_host, server_post_port=8888, server_port_range=[8889, 9010])

with open('config.txt', 'r', encoding='utf-8') as file:
    content = file.read().split('\n')
    print(content)
recv = Client(server_host=content[0].split('=')[1], server_post_port=int(content[1].split('=')[1]), server_port_range=eval(content[2].split('=')[1]))



gradient_text_html = """
<style>
.gradient-text {
    font-weight: bold;
    background: -webkit-linear-gradient(left, #a8ff78, #42ffc6);
    background: linear-gradient(to right, #a8ff78, #42ffc6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    display: inline;
    font-size: 8em;
}
</style>
<div class="gradient-text">Focus</div>
"""

st.markdown(gradient_text_html, unsafe_allow_html=True)

st.markdown("# Introduction")
intro1='''
Thank you for choosing our cutting-edge application designed to assess and monitor your focus and concentration levels in real-time. By leveraging advanced sensor technology and intelligent algorithms, this tool provides valuable insights into your mental state, helping you enhance productivity and optimize your cognitive performance.
'''
st.markdown(intro1)

with st.expander("See explanation"):

    intro2='''
    To begin using the application, please adjust the slider displayed below to set your preferred sensitivity level for detection. The slider allows you to customize the detection settings according to your needs, ensuring accurate and personalized feedback. Once you have adjusted the slider to your desired level, click the Start button to initiate the detection process.
    '''
    st.markdown(intro2)

    intro3='''
    The application will begin analyzing your focus and concentration levels immediately after you click start. Please ensure you are in a comfortable and distraction-free environment for the most accurate results. We recommend maintaining a steady posture and avoiding unnecessary movement during the detection process.
    '''
    st.markdown(intro3)

    intro4='''
    If you need assistance or encounter any issues, our support team is available to help. We hope this application becomes a valuable tool in your journey to enhanced focus and mental clarity.
    '''
    st.markdown(intro4)



st.markdown("# Action")
left, middle, right = st.columns([2,1,1])

st.markdown("# Selector")
col1, col2 = st.columns(2)

with col1:
    slider1 = st.slider("Row 1, Col 1", 0, 10, 1, key="slider1")
    st.metric("Metric 1", f"{slider1} Minute")

# with col2:
#     slider2 = st.slider("Row 1, Col 2", 0, 100, 30, key="slider2")
#     st.metric("Metric 2", f"{slider2} Age")

# col3, col4 = st.columns(2)
# with col3:
#     slider3 = st.slider("Row 2, Col 1", 0, 100, 75, key="slider3")
#     st.metric("Metric 3", f"{slider3} Happiness")
# with col4:
#     slider4 = st.slider("Row 2, Col 2", 0, 100, 100, key="slider4")
#     st.metric("Metric 4", f"{slider4} Detection Strength")


if left.button("Start!", use_container_width=True):
    left.markdown("You clicked the Start button.")
    recv.post(key='M5', msg=str(slider1 * 60), buf_size=2, trans_rate=2)

if middle.button("Connect", use_container_width=True):
    recv.post(key='M5', msg="connect", buf_size=2, trans_rate=2)
    # middle.markdown("You clicked the Connect button.")
    while True:
        state=recv.get_data(key='M5')[-1]
        if state != 'NOD':
            middle.markdown("Success")
            break
        time.sleep(0.5)



if right.button("Reset", use_container_width=True):
    right.markdown("You clicked the Reset button.")
    recv.post(key='M5', msg="stop", buf_size=2, trans_rate=2)






