"""
WeakNews-V1.0 Android APK Entrypoint (Python / Kivy + WebView)
Android cihazda asset yolunu otomatik bulup WebView açar; hata olursa ekrana yazar.
"""

import os
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.label import Label
from kivy.utils import platform


def _resolve_html_url():
    """APK icindeki www/index.html yolunu bulur."""
    candidates = [
        "www/index.html",
        "app/www/index.html",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "www", "index.html"),
    ]
    for rel in candidates:
        if os.path.exists(rel):
            return "file://" + os.path.abspath(rel)
    return "file:///android_asset/www/index.html"


class WeakNewsAndroidApp(App):
    """WeakNews-V1.0 mobil uygulama sarmalayicisi."""

    def build(self):
        self.status_label = Label(
            text="WeakNews-V1.0 yukleniyor...",
            halign="center",
            valign="middle",
        )
        if platform == "android":
            Clock.schedule_once(self._launch_android_webview, 0.35)
        return self.status_label

    def _set_status(self, msg):
        """Ekrandaki durum yazisini guvenli sekilde gunceller."""
        try:
            self.status_label.text = str(msg)
        except Exception:
            pass

    def _launch_android_webview(self, _dt):
        """Android WebView bilesenini olusturup yerel index.html dosyasini yukler."""
        try:
            from android.runnable import run_on_ui_thread
            from jnius import autoclass

            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            WebView = autoclass("android.webkit.WebView")
            WebViewClient = autoclass("android.webkit.WebViewClient")
            Color = autoclass("android.graphics.Color")

            target_url = _resolve_html_url()

            @run_on_ui_thread
            def _open():
                try:
                    activity = PythonActivity.mActivity
                    if activity is None:
                        Clock.schedule_once(lambda _t: self._set_status("Activity hazir degil"), 0)
                        return

                    web_view = WebView(activity)
                    settings = web_view.getSettings()
                    settings.setJavaScriptEnabled(True)
                    settings.setDomStorageEnabled(True)
                    settings.setDatabaseEnabled(True)
                    settings.setAllowFileAccess(True)
                    settings.setMixedContentMode(0)
                    settings.setMediaPlaybackRequiresUserGesture(False)

                    web_view.setBackgroundColor(Color.parseColor("#070b14"))
                    web_view.setWebViewClient(WebViewClient())
                    web_view.loadUrl(target_url)
                    activity.setContentView(web_view)
                except Exception as inner_exc:
                    Clock.schedule_once(
                        lambda _t, e=inner_exc: self._set_status(f"WebView hatasi:\n{e}"),
                        0,
                    )

            _open()
        except Exception as exc:
            self._set_status(f"WebView baslatilamadi:\n{exc}")


if __name__ == "__main__":
    WeakNewsAndroidApp().run()
