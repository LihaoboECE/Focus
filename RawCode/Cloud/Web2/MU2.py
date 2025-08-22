from pathlib import Path

import streamlit as st

dir_path = Path(__file__).parent

def run():
    page = st.navigation(
        [
            st.Page(
                dir_path / "pages/Home.py", title="Home", icon=""
            ),

            st.Page(
                dir_path / "pages/Data.py", title="Data", icon=""
            ),

            st.Page(
                dir_path / "pages/Running.py", title="Running", icon=""
            ),

            st.Page(
                dir_path / "pages/Record_modified.py", title="Record", icon=""
            ),

            st.Page(
                dir_path / "pages/EEG.py", title="EEG DataFlow (beta)", icon=""
            ),

        ]
    )
    page.run()



if __name__ == "__main__":
    run()