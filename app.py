import os

from app import create_app


app = create_app()


if __name__ == "__main__":
    dev_reload = os.environ.get("APP_DEV_RELOAD", "").strip().lower() in {"1", "true", "yes", "on"}
    app.config["TEMPLATES_AUTO_RELOAD"] = dev_reload
    app.run(
        host=app.config["APP_HOST"],
        port=app.config["APP_PORT"],
        debug=dev_reload,
        threaded=True,
        use_reloader=dev_reload,
    )
