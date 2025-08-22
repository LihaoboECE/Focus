import streamlit as st
import time
from PIL import Image
import base64
import numpy as np

#Fix Import client
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

#PI Image
from client import Client

st.set_page_config(layout="wide")

# server_host = '192.168.137.1'
# recv = Client(server_host=server_host, server_post_port=8888, server_port_range=[8889, 9010])

with open('config.txt', 'r', encoding='utf-8') as file:
    content = file.read().split('\n')
    print(content)
recv = Client(server_host=content[0].split('=')[1], server_post_port=int(content[1].split('=')[1]), server_port_range=eval(content[2].split('=')[1]))

# recv.post(key='M2', msg='grade', buf_size=2, trans_rate=4)
# recv.post(key='M2', msg='grade', buf_size=2, trans_rate=10)
# recv.post(key='M5', msg='NAN', buf_size=1, trans_rate=10)


@st.cache_data
def load_images():
    return {
        "P05": Image.open("./Element/P05.png"),
        "P04": Image.open("./Element/P04.png"),
        "P03": Image.open("./Element/P03.png"),
    }



st.markdown(
    """
    <style>
    .metric-title {
        font-size: 20px; /* Adjust the title font size */
    }
    .metric-value {
        font-size: 60px; /* Adjust the value font size */
    }
    .metric-delta {
        font-size: 20px; /* Adjust the delta font size */
    }
    </style>
    """,
    unsafe_allow_html=True
)
state_placeholder = st.empty()


st.markdown("# State")

#col01=st.columns(1)[0]
col0=st.empty()

#st.markdown('Your Concentration level is great now!')


col1, col2, col3 = st.columns([1,1,1])
Holder1=col1.empty()
Holder2=col2.empty()
Holder3=col3.empty()

st.markdown("# Loading Bar")

progress_placeholder = st.empty()
progress_text = "Operation in progress. Please wait."
with progress_placeholder:
    my_bar = st.progress(0, text=progress_text)

st.markdown("# Dashboard")
col4, col5, col6 = st.columns([1,1,1])
Holder4=col4.empty()
Holder5=col5.empty()
Holder6=col6.empty()

col7, col8, col9 = st.columns([1,1,1])
Holder7=col7.empty()
Holder8=col8.empty()
Holder9=col9.empty()



# Main content
st.markdown("# Action")

if st.button("End",use_container_width=True):
    st.markdown("You clicked the End button.")
    recv.post(key='M5', msg='stop', buf_size=2, trans_rate=100)

# audio_file= open('./Element/TTS.mp3', 'rb').read()
#
# st.markdown("# Audio")
# if st.button('Play Audio'):
#     st.audio(audio_file, format='audio/mp3', autoplay=True)

recv.post(key='M2', msg='grade', buf_size=2, trans_rate=100)
recv.post(key='M5', msg='NAN', buf_size=1, trans_rate=100)
latest_post = time.time()

while True:

    if time.time()-latest_post >= 2:
        recv.post(key='M2', msg='grade', buf_size=2, trans_rate=100)
        recv.post(key='M5', msg='NAN', buf_size=1, trans_rate=100)
        latest_post = time.time()

    wave_raw1= recv.get_data(key='M2', clear=False)
    wave1 = eval(wave_raw1[-1])
    diff = np.array(wave1) - np.array(eval(wave_raw1[0]))
    slider1 = wave1[5]

    images = load_images()
    if slider1 <= 80:
        selected_image = images["P04"]
        focus = 'Please Pay Attention'
    elif 80 < slider1 <= 120:
        selected_image = images["P05"]
        focus = 'Start Concentrated'
    else:
        selected_image = images["P03"]
        focus = 'Focused'

    with state_placeholder:
        st.image(selected_image, use_container_width=True)

    # with col01:
    #     # st.markdown('<div class="metric-title">Focus</div>', unsafe_allow_html=True)
    #     st.markdown('<div class="metric-value">'+focus+'</div>', unsafe_allow_html=True)
    #     st.markdown('<div class="metric-delta">-1.2</div>', unsafe_allow_html=True)
    Mark = int(10*(np.log10((wave1[5]/33)+1)))

    if Mark > 10:
        Mark = 10

    with col0:
        st.metric("Focus",focus,)

    with Holder1:
        st.metric("Focus",str(Mark)+"/10 Marks")

    # with Holder2:
    #     st.metric("Mind")
    # with Holder2:
    #     st.metric("Increment")
    #


    with Holder4:
        st.metric("Alpha", "{:.2f}".format(wave1[2]), "{:.2f}".format(diff[2]))
    with Holder5:
        st.metric("Beta", "{:.2f}".format(wave1[3]), "{:.2f}".format(diff[3]))#3
    with Holder6:
        st.metric("Delta", "{:.2f}".format(wave1[0]), "{:.2f}".format(diff[0]))#0

    with Holder7:
        st.metric("Gamma", "{:.2f}".format(wave1[4]), "{:.2f}".format(diff[4]))#4
    with Holder8:
        st.metric("Theta", "{:.2f}".format(wave1[1]), "{:.2f}".format(diff[1]))#1
    with Holder9:
        st.metric("Grade", "{:.2f}".format(wave1[5]), "{:.2f}".format(diff[5]))#5

    # start_time = time.time()
    remain_time = recv.get_data(key='M5',clear=False)[-1]
    # print("time:", time.time() - start_time)

    if remain_time == 'NAN':
        progress_placeholder.empty()
    else:
        with progress_placeholder:
            # my_bar = st.progress(0, text=progress_text)
            # st.write(remain_time+"%")
            my_bar.progress(int(remain_time), text=progress_text)

            # for percent_complete in range(100):
            #     time.sleep(0.1)
            #     my_bar.progress(percent_complete + 1, text=progress_text)





