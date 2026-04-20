from ntd_tiem_nang_service import create_app
from ntd_tiem_nang_service.config import Settings


settings = Settings.from_env()
app = create_app(settings)


if __name__ == "__main__":
    app.run(
        host=settings.host,
        port=settings.port,
        debug=False,
        threaded=True,
    )
