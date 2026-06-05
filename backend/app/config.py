"""Application settings loaded from environment variables.

Uses Pydantic Settings so every config value is validated on startup.
If a required variable is missing, the app fails fast with a clear error
instead of crashing later with a confusing one.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All environment-driven configuration for the backend."""

    # --- Core service connections ---
    DATABASE_URL: str
    NEO4J_URI: str
    NEO4J_USER: str
    NEO4J_PASSWORD: str
    REDIS_URL: str

    # --- AI / external API keys ---
    GEMINI_API_KEY: str
    BHASHINI_API_KEY: str = ""
    SARVAM_API_KEY: str = ""        # Indic ASR/TTS — easier to get than Bhashini
    OWM_API_KEY: str = ""

    # data.gov.in API key — daily mandi (commodity) prices from Agmarknet.
    # Free at https://data.gov.in (sign up → My Account → Generate API Key).
    DATA_GOV_IN_API_KEY: str = ""

    # --- JWT signing ---
    # Must be overridden in production. Used to sign access/refresh tokens
    # AND as the pepper for OTP hashes (so leaked Redis data is useless).
    SECRET_KEY: str = "dev-only-change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_HOURS: int = 24
    REFRESH_TOKEN_DAYS: int = 30

    # --- OTP (phone login) ---
    OTP_LENGTH: int = 6
    OTP_TTL_SECONDS: int = 300         # 5 minutes
    OTP_RATE_LIMIT_PER_HOUR: int = 3

    # --- Twilio (SMS + WhatsApp) ---
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_FROM_NUMBER: str = ""
    # Optional dedicated WhatsApp from-number; Twilio's sandbox uses
    # +14155238886 regardless of your SMS number. If blank we fall back
    # to TWILIO_FROM_NUMBER.
    TWILIO_WHATSAPP_FROM: str = ""
    # Surfaced to the mobile WhatsApp opt-in card so farmers know what
    # to text the sandbox number — e.g. 'purple-tiger' for "join purple-tiger".
    TWILIO_SANDBOX_JOIN_KEYWORD: str = ""

    # --- Expo push (free; no FCM/APNs config needed) ---
    # The Expo push service at https://exp.host/--/api/v2/push/send is open
    # — set EXPO_ACCESS_TOKEN only if you want higher rate limits in prod.
    EXPO_PUSH_URL: str = "https://exp.host/--/api/v2/push/send"
    EXPO_ACCESS_TOKEN: str = ""

    # --- Google Cloud Vision (Soil Health Card OCR) ---
    # Path to the service account JSON, inside the backend container.
    # The host-side file lives at backend/google-vision-key.json which is
    # volume-mounted at /app/google-vision-key.json (see docker-compose.yml).
    # When this path doesn't exist, get_ocr_parser() falls back to the stub.
    GOOGLE_APPLICATION_CREDENTIALS: str = "/app/google-vision-key.json"

    # --- Observability / Error Tracking (Tier 3 Item 15) ---
    # Leave SENTRY_DSN blank for stub mode — errors are then captured in a
    # Redis-backed ring buffer viewable at /api/v1/admin/errors. Set a real
    # DSN (sentry.io free tier — 5k events/month) to ship to Sentry.
    SENTRY_DSN: str = ""
    SENTRY_ENVIRONMENT: str = ""           # falls back to ENVIRONMENT if blank
    SENTRY_TRACES_SAMPLE_RATE: float = 0.1
    SENTRY_SEND_PII: bool = False
    # Max events the stub Redis ring buffer keeps. Bigger = more memory.
    ERROR_SINK_MAX: int = 200

    # --- Twilio Voice (IVR for critical alerts to feature-phone farmers) ---
    # Optional dedicated voice from-number; falls back to TWILIO_FROM_NUMBER.
    # Note: sandbox WhatsApp numbers do NOT support voice — a real Twilio
    # phone number is required for production voice delivery.
    TWILIO_FROM_VOICE_NUMBER: str = ""
    # Publicly reachable base URL where Twilio can fetch our TwiML webhook.
    # For local development use ngrok: `ngrok http 8000` then paste the
    # https://xxx.ngrok.io URL here. Twilio will GET
    # {TWIML_BASE_URL}/api/v1/twiml/voice/{advisory_id} when the call connects.
    TWIML_BASE_URL: str = ""
    # Polly voice for Hindi TTS — Aditi is the female Hindi voice, Polly.Kajal
    # is also available. Both render Devanagari well.
    TWILIO_VOICE_TTS_VOICE: str = "Polly.Aditi"
    TWILIO_VOICE_TTS_LANG:  str = "hi-IN"

    # --- Vector store (ChromaDB) ---
    CHROMA_HOST: str = "chromadb"
    CHROMA_PORT: int = 8000
    CHROMA_COLLECTION: str = "krishi_knowledge"

    # --- Embedding model ---
    # Multilingual MiniLM handles Hindi+English in one model (~470 MB).
    EMBEDDING_MODEL: str = (
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )

    # --- LLM (Google Gemini) ---
    GEMINI_MODEL: str = "gemini-2.5-flash"
    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_TOKENS: int = 4096

    # --- RAG chunking ---
    CHUNK_WORDS: int = 400        # ~512 tokens
    CHUNK_OVERLAP_WORDS: int = 50  # ~50-token overlap
    RAG_TOP_K: int = 5

    # --- App metadata ---
    APP_NAME: str = "Krishi Mitra"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"

    # --- Celery ---
    # Set to True for unit tests / verification scripts that need .delay() to
    # run synchronously. In production (and now in dev with worker+beat
    # running) leave it False so tasks get queued for the real worker.
    CELERY_TASK_ALWAYS_EAGER: bool = False

    # --- CORS: origins allowed to call the API (mobile app, dashboard) ---
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",   # Next.js dashboard
        "http://localhost:8081",   # Expo dev server
        "http://localhost:19006",  # Expo web
    ]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (read the .env file only once)."""
    return Settings()
