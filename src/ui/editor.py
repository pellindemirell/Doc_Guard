"""Inline Custom Components v2; no Node build or remote scripts."""
import base64
from io import BytesIO
from pathlib import Path

import streamlit as st

from src.workflow import DocumentSession

ASSETS = Path(__file__).with_name("editor_assets")
editor_component = st.components.v2.component(
    "docguard_review_editor",
    html=(ASSETS / "editor.html").read_text(encoding="utf-8"),
    css=(ASSETS / "editor.css").read_text(encoding="utf-8"),
    js=(ASSETS / "editor.js").read_text(encoding="utf-8"),
)


def render_editor(session: DocumentSession, on_change):
    buffer = BytesIO()
    session.image.save(buffer, format="PNG")
    key = f"editor_{session.document_id}"

    def receive_event():
        event = st.session_state.get(key, {}).get("event")
        # Trigger resets are not user edits. Old document callbacks must be inert.
        if event is None or st.session_state.get("document") is not session:
            return
        try:
            changed = session.apply_event(event)
            if isinstance(event, dict) and event.get("document_id") == session.document_id:
                st.session_state["active_id"] = event.get("active_id")
            if changed:
                on_change()
        except (ValueError, TypeError, KeyError) as error:
            session.invalidate()
            on_change()
            st.session_state["editor_error"] = str(error) if isinstance(error, ValueError) else "Kutu değişikliği doğrulanamadı; görüntü sınırlarını kontrol edin."

    return editor_component(
        key=key,
        data={"document_id": session.document_id, "revision": session.revision,
              "width": session.image.width, "height": session.image.height,
              "image": "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii"),
              "detections": [d.to_dict() for d in session.detections],
              "active_id": st.session_state.get("active_id")},
        default={"event": None}, on_event_change=receive_event,
    )
