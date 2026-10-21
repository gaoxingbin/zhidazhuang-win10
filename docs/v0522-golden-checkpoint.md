# 0.522 golden ratio display revision checkpoint

Base: completed 0.522 commit 987bd77684bf15b68bbb890e29dc475148f93040.
Branch: v0522-golden-ratio-20261021. Original release retained.
Only runtime change: summary grid weights 55:34 (61.8:38.2 within native pixel rounding) and move the existing gutter padding onto the divider so actual card widths follow the requested ratio.
Every core module, APP_VERSION, desktop_app handler, profile path, installer AppId and installed folder remains unchanged from 0.522. Installer filename/release tag distinguish this UI revision. It reuses existing 0.522 records after normal close and installation; no import required.
Native resizing measurements and Windows installer validation pending. No actual user data modified remotely.
