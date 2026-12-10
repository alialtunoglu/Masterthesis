import unittest

from streamlit.testing.v1 import AppTest


class StreamlitVitPageTests(unittest.TestCase):
    def test_vit_page_selection_order_and_config(self):
        # Entered through the main app so st.page_link can resolve the target.
        app = AppTest.from_file("app/streamlit_app.py").run(timeout=60)
        app.switch_page(
            "pages/6_Vision_Transformer_Teacher_Experiments.py"
        ).run(timeout=60)
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox[0].label, "Veri seti")
        self.assertEqual(app.selectbox[1].label, "Teacher model")
        self.assertEqual(app.selectbox[2].label, "Ayar şablonu")
        self.assertIn("swin_v2_t.json", app.selectbox[2].value)

    def test_results_explorer_tabs_are_short_and_match_their_headings(self):
        app = AppTest.from_file("app/pages/4_Results_Explorer.py").run(timeout=60)
        self.assertFalse(app.exception)
        labels = [tab.label for tab in app.tabs]
        # "Tables" also held two bar charts, and two labels contradicted the
        # Turkish heading rendered directly beneath them.
        self.assertEqual(
            labels,
            ["Sonuçlar", "Baseline raporları", "Artifactler", "İçe Aktar", "Karşılaştırma ve Rapor"],
        )
        self.assertTrue(all(len(label) <= 18 for label in labels[:4]), labels)


if __name__ == "__main__":
    unittest.main()
