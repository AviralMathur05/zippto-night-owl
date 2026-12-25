from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
st.set_page_config(page_title='Zippto | Night Owl',layout='wide')
components.html(Path('NightOwl.html').read_text(),height=1150,scrolling=True)
