"""Streamlit entry point. User documents live in this browser session only."""
import streamlit as st

from src.config import get_mode
from src.high_recall import analyze_document
from src.image_io import ImageInputError, document_input, public_samples
from src.runtime import OcrError
from src.ui.editor import render_editor
from src.ui.styles import BRAND, STYLE
from src.workflow import DocumentSession


st.set_page_config(page_title="DocGuard · Intelligent Sensitive Data Redaction Studio", page_icon="assets/favicon.svg", layout="wide")
st.html(STYLE)
st.html(BRAND)
mode = get_mode()


def input_key(name):
    return f"{name}_{st.session_state.get('input_generation', 0)}"


def clear_document():
    # Deleting widget state does not reset what the browser still shows (e.g. the
    # uploader's file chip). Fresh input keys remount the widgets empty.
    generation = st.session_state.get("input_generation", 0) + 1
    for key in list(st.session_state):
        del st.session_state[key]
    st.session_state["input_generation"] = generation


def invalidate_review():
    st.session_state["reviewed"] = False


def open_document(image):
    for key in list(st.session_state):
        if key.startswith("editor_"):
            del st.session_state[key]
    st.session_state["document"] = DocumentSession(image)
    st.session_state["reviewed"] = False
    st.session_state.pop("active_id", None)


heading, controls = st.columns([5, 1])
with heading:
    st.html(f'<span class="ds-mode">{"Demo · yalnız kurgu örnekler" if mode == "demo" else "Yerel · bu bilgisayarda"}</span>')
    st.html('<div class="ds-title">Privacy Beyond the Surface</div><p class="ds-subtitle">Hassas alanları bulun, kutuları gözden geçirin ve seçtiğiniz alanları kalıcı olarak kapatan yeni bir PNG indirin.</p>')
with controls:
    st.button("Temizle", on_click=clear_document, width="stretch")
st.html('<div class="ds-steps">Belge seç &nbsp; / &nbsp; Analiz et &nbsp; / &nbsp; İncele ve düzenle &nbsp; / &nbsp; Onayla ve indir</div>')

with st.container(border=True):
    if mode == "demo":
        st.subheader("Kurgusal bir belgeyle başlayın", anchor=False)
        st.caption("Bu demo gerçek belge kabul etmez. Örneklerdeki kimlik ve IBAN değerleri bilerek checksum geçersizdir.")
    else:
        st.subheader("Belge seçin", anchor=False)
        st.caption("Yerel sunucuyu yalnız 127.0.0.1 üzerinde kullanın. PNG/JPEG · en fazla 10 MiB, 12 milyon piksel ve 6000 px kenar.")
    samples = public_samples()
    choice, action = st.columns([4, 1])
    with choice:
        selected = st.selectbox("Sentetik örnek", samples, format_func=lambda s:f"{s['sample_id']} · {s['title']}", index=None,
                                placeholder="Bir örnek seçin…", key=input_key("sample_choice"))
    with action:
        st.write("")
        if st.button("Örneği aç", disabled=selected is None, width="stretch"):
            try:
                open_document(document_input(mode, sample_id=selected["sample_id"]))
            except ImageInputError as error:
                st.error(str(error))
    if mode == "local":
        upload = st.file_uploader("Yerel PNG/JPEG görüntüsü", type=["png", "jpg", "jpeg"],
                                  key=input_key("local_upload"))
        if st.button("Yüklenen görüntüyü aç", disabled=upload is None):
            try:
                open_document(document_input(mode, upload=upload.getvalue()))
            except ImageInputError as error:
                st.error(str(error))

document = st.session_state.get("document")
if document is not None:
    st.warning("Otomatik tespit alan kaçırabilir. Paylaşmadan önce belgenin tamamını gözle kontrol edin; satıra bölünmüş ve dönük alanları elle kapatın.")
    analyze, info = st.columns([1, 4])
    with analyze:
        if st.button("Yeniden analiz et" if document.analyzed else "Analiz et", type="primary", width="stretch"):
            with st.spinner("Metin ve alanlar bu oturumda analiz ediliyor…"):
                document.replace([])
                invalidate_review()
                try:
                    document.replace(analyze_document(document.image))
                    document.mark_analyzed()
                except OcrError as error:
                    document.mark_analyzed(str(error))
            st.rerun()
    with info:
        st.caption(f"{document.image.width} × {document.image.height} px · {len(document.detections)} alan · Değerler alan listesine yazılmaz.")
    if document.ocr_error:
        st.warning(document.ocr_error)
    elif document.analyzed:
        edited = " Alanlar sonradan düzenlendi; güncel alan sayısı yukarıda." if document.edited_since_analysis else ""
        st.success(f"Analiz tamamlandı: {document.analysis_count} aday.{edited} Manuel alan ekleyerek incelemeyi tamamlayın.")
    if error := st.session_state.pop("editor_error", None):
        st.error(error)
    render_editor(document, invalidate_review)
    st.divider()
    reviewed = st.checkbox("Tüm belgeyi gözden geçirdim; otomatik tespit alan kaçırabilir.", key="reviewed")
    selected_count = sum(len(d.boxes) for d in document.detections if d.selected)
    if st.button("Sansürlenmiş PNG oluştur", type="primary", disabled=not reviewed or selected_count == 0):
        try:
            document.approve_and_export(reviewed=reviewed)
        except ValueError as error:
            st.error(str(error))
    if document.downloadable:
        st.success(f"{selected_count} kutu opak siyah piksellerle kapatıldı. Yalnız seçili alanlar silindi; tüm hassas içeriğin yakalandığı garanti edilmez.")
        before, after = st.columns(2)
        with before:
            st.markdown("**Önce**")
            st.image(document.image, width="stretch")
        with after:
            st.markdown("**Sonra · indirilecek gerçek PNG**")
            st.image(document.output, width="stretch")
        st.download_button("PNG indir", data=document.output, file_name="docguard-redacted.png",
                           mime="image/png", type="primary", on_click="ignore")
else:
    st.info("Örneği seçip açın. Gerçek belgeler için README’deki yerel çalışma adımlarını izleyin.")

st.html('<div class="ds-footer"><strong>İnsan incelemesi her zaman gerekli.</strong> Format ve checksum kontrolü aidiyet doğrulamaz. Kaynak belge temizleyene kadar oturumda görünebilir. Tam bellek silme veya hukuki uyumluluk garantisi yoktur. PDF desteği bu sürüme dahil değildir.</div>')
