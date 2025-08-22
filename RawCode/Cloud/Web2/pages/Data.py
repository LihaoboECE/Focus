import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
import time
from PIL import Image
import time


#Fix Import client
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

#PI Image
import cv2
from client import Client

#Initial
st.set_page_config(layout="wide")

# server_host = '192.168.137.1'
# recv = Client(server_host=server_host, server_post_port=8888, server_port_range=[8889, 9010])

with open('config.txt', 'r', encoding='utf-8') as file:
    content = file.read().split('\n')
    print(content)
recv = Client(server_host=content[0].split('=')[1], server_post_port=int(content[1].split('=')[1]), server_port_range=eval(content[2].split('=')[1]))

#recv.post(key='M4', msg='3', buf_size=1, trans_rate=60)
recv.post(key='M4', msg='3', buf_size=1, trans_rate=500)
recv.post(key='M3', msg='grade', buf_size=1, trans_rate=500)
latest_post = time.time()

if 'data1' not in st.session_state or st.session_state['data1'].empty:
    st.session_state['data1'] = pd.DataFrame({'Alpha': [0], 'Beta': [0], 'Gamma': [0]})
if 'data2' not in st.session_state or st.session_state['data2'].empty:
    st.session_state['data2'] = pd.DataFrame({'Delta': [0], 'Theta': [0], 'Grade': [0]})

#UI
st.markdown("# Face Detection")
image_placeholder = st.empty()

st.markdown("# Waveform")
chart_container_1 = st.empty()
chart_container_2 = st.empty()
print(">>>>>>>run")


while True:
    # recv.post(key='M4', msg='3', buf_size=1, trans_rate=300)
    # recv.post(key='M3', msg='grade', buf_size=1, trans_rate=4)
    if time.time() - latest_post >= 50:
        recv.post(key='M4', msg='3', buf_size=1, trans_rate=500)
        recv.post(key='M3', msg='grade', buf_size=1, trans_rate=500)
        latest_post = time.time()

    source = recv.get_data(key='M4')
    wave_raw = recv.get_data(key='M3')

    video = source[-1]
    img = cv2.imdecode(video, 1)
    #cv2.imshow("Stream", img)  # 把图像显示在窗口中
    #cv2.waitKey(1)  # 延时等待，防止出现窗口无响应

    #image_array = np.array(img)
    #st.write(f"Image Array Shape: {image_array.shape}")
    #st.image(image_array, caption="RGB Image", use_container_width=True) #use_container_width=True

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    if img is not None:
        image_placeholder.image(img_rgb,width=1000)
    else:
        st.write("Failed to decode image or no video data received.")

    # if 'lock' not in st.session_state:
    #     st.session_state['lock'] = False
    #
    # while st.session_state['lock']:
    #     pass  # Wait until the lock is released
    #
    # st.session_state['lock'] = True  # Acquire the lock
    #

    wave = np.expand_dims(eval(wave_raw[0]),axis=0)


    last_row_data1 = st.session_state['data1'].iloc[-1]
    changes_data1 = np.random.randn(1, 3).cumsum(axis=0)
    new_rows_data1 = pd.DataFrame({
        'Alpha':  wave[:,2],
        'Beta': wave[:,3],
        'Gamma': wave[:,4]
    })

    st.session_state['data1'] = pd.concat(
        [st.session_state['data1'], new_rows_data1],
        ignore_index=True
    ).iloc[-100:].reset_index(drop=True)

    last_row_data2 = st.session_state['data2'].iloc[-1]
    changes_data2 = np.random.randn(5, 3).cumsum(axis=0)
    new_rows_data2 = pd.DataFrame({
        'Delta': wave[:,0],
        'Theta': wave[:,1],
        'Grade': wave[:,5]
    })
    st.session_state['data2'] = pd.concat([st.session_state['data2'], new_rows_data2], ignore_index=True).iloc[
                                -100:].reset_index(drop=True)

    # st.session_state['lock'] = False  # Release the lock

    data1_melted = st.session_state['data1'].reset_index().melt('index', var_name='variable', value_name='value')
    data2_melted = st.session_state['data2'].reset_index().melt('index', var_name='variable', value_name='value')

    line_chart_1 = alt.Chart(data1_melted).mark_line().encode(
        x='index:Q',
        y='value:Q',
        color=alt.Color('variable:N',
                        scale=alt.Scale(domain=['Alpha', 'Beta', 'Gamma'], range=['blue', 'green', 'red'])),
        tooltip=['variable:N', 'value:Q']
    ).properties(
        title="Chart 1: Data for Alpha, Beta, Gamma",
        width=700,
        height=400
    )

    line_chart_2 = alt.Chart(data2_melted).mark_line().encode(
        x='index:Q',
        y='value:Q',
        color=alt.Color('variable:N',
                        scale=alt.Scale(domain=['Delta', 'Theta', 'Grade'], range=['purple', 'orange', 'cyan'])),
        tooltip=['variable:N', 'value:Q']
    ).properties(
        title="Chart 2: Data for Delta, Epsilon, Zeta",
        width=700,
        height=400
    )

    with chart_container_1:
        st.altair_chart(line_chart_1, use_container_width=True)

    with chart_container_2:
        st.altair_chart(line_chart_2, use_container_width=True)

    time.sleep(0.01)
