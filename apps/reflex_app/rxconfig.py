import reflex as rx

# Try to use TailwindV4Plugin if available (Reflex 0.6+)
plugins = []
try:
    plugins.append(rx.plugins.TailwindV4Plugin())
except AttributeError:
    pass

try:
    plugins.append(rx.plugins.SitemapPlugin())
except AttributeError:
    pass

config = rx.Config(
    app_name="reflex_app",
    plugins=plugins,
)