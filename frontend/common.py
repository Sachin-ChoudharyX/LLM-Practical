import streamlit as st
import requests

def api_request(method, endpoint, **kwargs):
    try:
        timeout = kwargs.pop("timeout", 180)
        response = requests.request(method, endpoint, timeout=timeout, **kwargs)
        response.raise_for_status()
        return response.json()
    
    except requests.RequestException as error:
        if error.response is not None:
            try:
                body = error.response.json()
            except ValueError:
                body = None
            detail = body.get("detail") if isinstance(body, dict) else None
            st.error(detail if isinstance(detail, str) else error.response.text)
        else:
            st.error(f"Backend connection failed: {error}")
        return None
