from flask import Flask


def register_template_filters(app: Flask) -> None:
	@app.template_filter("datefmt")
	def _datefmt(value, fmt="%Y-%m-%d"):
		try:
			return value.strftime(fmt) if value else ""
		except Exception:
			return ""
