import streamlit as st
import csv
import random
import os
import numpy as np


#Fix Import client
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

#PI Image
from client import Client

st.set_page_config(layout="wide")


# directory = './Backend/Data'
# server_host = '192.168.137.1'
# recv = Client(server_host=server_host, server_post_port=8888, server_port_range=[8889, 9010], save_foldar=directory)

with open('config.txt', 'r', encoding='utf-8') as file:
    content = file.read().split('\n')
    print(content)
directory = content[3].split('=')[1]
recv = Client(server_host=content[0].split('=')[1], server_post_port=int(content[1].split('=')[1]), server_port_range=eval(content[2].split('=')[1]), save_foldar=directory)

#recv.post(key='M4', msg='3', buf_size=1, trans_rate=60)



def load_data_from_csv(file_path):
    matrix_data = []
    try:
        with open(file_path, 'r') as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) < 2:
                    continue
                a_column_data = row[0].split(': ')[0].strip()
                b_column_data = row[1].strip('[]').split(',')
                if len(b_column_data) == 7:
                    matrix_row = [a_column_data] + b_column_data
                    matrix_data.append(matrix_row)
                else:
                    print(f"Data row in file {file_path} does not contain 6 elements.")
    except Exception as e:
        st.error(f"Failed to read file {file_path}: {e}")

    return matrix_data

def receive_data(directory):
    data_list = []

    for filename in os.listdir(directory):
        print(filename)
        if filename.endswith(".csv"):
            file_path = os.path.join(directory, filename)
            matrix_data = load_data_from_csv(file_path)
            if matrix_data:
                # Assuming the first column is timestamps, used for x-axis
                time_stamps = [int(float(row[0])) for row in matrix_data]

                # Assuming the middle six columns are the data columns, used for y-axis
                data_columns = [[float(row[i]) for row in matrix_data] for i in range(1, 7)]


                # Calculate total focus time and actual focus time
                total_focus_time = len(matrix_data)
                actual_focus_time = sum(int(row[-1]) for row in matrix_data)


                # Calculate score and leaving times
                score = sum([np.multiply(float(row[6]), float(row[7])) for row in matrix_data]) / total_focus_time
                leaving_times = total_focus_time - actual_focus_time

                data_list.append({
                    'filename': filename,
                    'total_focus_time': total_focus_time,
                    'actual_focus_time': actual_focus_time,
                    'score': score,
                    'leaving_times': leaving_times,
                    'time_stamps': time_stamps,
                    'data_columns': data_columns
                })

    return data_list

# Set the page title
st.title('Records')

recv.get_csvdata()
data_list = receive_data(directory)

# Generate a button to simulate receiving data
if st.button('Get Data'):
    recv.get_csvdata()
    data_list = receive_data(directory)

if data_list:
    files = [data['filename'] for data in data_list]
    selected_file = st.selectbox("Select a file to view", files)

    selected_data = next((data for data in data_list if data['filename'] == selected_file), None)

    if selected_data:
        with st.expander(f"{' '.join(selected_data['filename'].split('.')[0].split('_'))}"):

            gradient_text_html = """
            <style>
            .gradient-text {
                font-weight: bold;
                background: -webkit-linear-gradient(left, #8E2DE2, #4A00E0);
                background: linear-gradient(to right, #8E2DE2, #4A00E0);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                display: inline;
                font-size: 3em;
            }
            </style>
            <div class="gradient-text">Result</div>
            """

            st.write(gradient_text_html, unsafe_allow_html=True)
            st.metric('Grade',int(selected_data['score']))
            st.write(f"**Total Focus Time**: {selected_data['total_focus_time']} seconds")
            st.write(f"**Actual Focus Time**: {selected_data['actual_focus_time']} seconds")
            st.write(f"**Leaving Time**: {selected_data['leaving_times']} seconds")
            #st.write(f"**Score**: {data['score']}")

            Tag=['Alpha', 'Beta', 'Gamma', 'Delta', 'Theta', 'Grade']

            selected_lines = st.multiselect("Select lines to display",
                                            ['Alpha', 'Beta', 'Gamma', 'Delta', 'Theta', 'Grade'])


            for i, column_data in enumerate(selected_data['data_columns'], start=1):
                if Tag[i - 1] in selected_lines:
                    st.markdown(f"## Waveform:" + Tag[i-1])
                    st.line_chart(column_data, use_container_width=False, width=400, color='#3f2b96') #width=720
    else:
        st.info("No Data Found")
