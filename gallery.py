
import streamlit as st
from pathlib import Path

images = [
    ("Mysore Painting", "01_mysore_painting.jpg"),
    ("Yakshagana", "02_yakshagana.jpg"),
    ("Dollu Kunitha", "03_dollu_kunitha.jpg"),
    ("Hoysala Architecture", "04_hoysala_architecture.jpg"),
    ("Karnataka Folk Art", "05_karnataka_folk_art.jpg"),
    ("Karnataka Handicrafts", "06_karnataka_handicrafts.jpg"),
    ("Bengaluru Heritage", "07_bengaluru_heritage.jpg"),
    ("Classical Dance", "08_classical_dance.jpg"),
]

def show_gallery():
    st.subheader("Karnataka Art Gallery")

    for i in range(0, len(images), 4):
        cols = st.columns(4)

        for col, (title, filename) in zip(cols, images[i:i + 4]):
            image_path = (
                Path(__file__).parent
                / "routesense_art_pictures"
                / filename
            )

            with col:
                if image_path.exists():
                    st.image(str(image_path), use_container_width=True)
                    st.caption(title)
                else:
                    st.warning(f"Missing image: {filename}")
