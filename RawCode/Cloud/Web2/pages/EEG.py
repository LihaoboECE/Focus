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


# server_host = '192.168.137.97'
# recv = Client(server_host=server_host, server_post_port=5555, server_port_range=[5556, 5560])

with open('config.txt', 'r', encoding='utf-8') as file:
    content = file.read().split('\n')
    print(content)
recv = Client(server_host=content[4].split('=')[1], server_post_port=int(content[5].split('=')[1]), server_port_range=eval(content[6].split('=')[1]))

recv.post(key='M6', msg='3', buf_size=1, trans_rate=1000)
latest_post = time.time()

if 'eeg' not in st.session_state or st.session_state['eeg'].empty:
    st.session_state['eeg'] = pd.DataFrame({'Channel 1': [0], 'Channel 2': [0]})


#UI
st.markdown("# Raw EEG DataFlow")
chart_container = st.empty()
print(">>>>>>>run")

while True:

    if time.time()-latest_post >= 4:
        recv.post(key='M6', msg='3', buf_size=1, trans_rate=1000)
        latest_post = time.time()

    wave_raw = recv.get_data(key='M6')
    wave = np.expand_dims(wave_raw[0], axis=0)


    # last_row_data = st.session_state['eeg'].iloc[-1]

    # changes_data = np.random.randn(1, 3).cumsum(axis=0)

    for i in range(wave.shape[1]):
        new_rows_data = pd.DataFrame({
            'Channel 1':  wave[:, i, 0],
            'Channel 2': wave[:, i, 1],
        })

        st.session_state['eeg'] = pd.concat(
            [st.session_state['eeg'], new_rows_data],
            ignore_index=True
        ).iloc[-1000:].reset_index(drop=True)


    data_melted = st.session_state['eeg'].reset_index().melt('index', var_name='variable', value_name='value')
    #
    # line_chart = alt.Chart(data_melted).mark_line().encode(
    #     x=alt.X('index:Q', axis=alt.Axis(title='Samples (ms)')),  # 修改 x 轴标签
    #     y=alt.Y('value:Q', axis=alt.Axis(title='Amplitude (µV)')),  # 修改 y 轴标签
    #     color=alt.Color('variable:N',
    #                     scale=alt.Scale(domain=['Channel 1', 'Channel 2'], range=['blue', 'green'])),
    #     tooltip=['variable:N', 'value:Q']
    # ).properties(
    #     title="EEG DataFlow",
    #     width=700,
    #     height=400
    # )

    line_chart = alt.Chart(data_melted).mark_line().encode(
        x=alt.X('index:Q', axis=alt.Axis(title='Time (ms)')),
        y=alt.Y('value:Q', axis=alt.Axis(title='Amplitude (µV)')),
        color=alt.Color('variable:N',  # 可选：每个子图内按颜色区分
                        scale=alt.Scale(domain=['Channel 1', 'Channel 2'], range=['blue', 'green'])),
        tooltip=['variable:N', 'value:Q']
    ).properties(
        width=700,
        height=400
    ).facet(
        row=alt.Row('variable:N', title=None, header=alt.Header(title=None, labels=False))  # 按 `variable` 拆分成两行子图
    )

    with chart_container:
        st.altair_chart(line_chart, use_container_width=True)

    time.sleep(0.001)
