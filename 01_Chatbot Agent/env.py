import os
import dotenv

dotenv.load_dotenv()

def get_env_var(key: str) -> str:
    value = os.getenv(key)
    if value is None:
        raise ValueError(
            f"{key} 환경 변수가 설정되지 않았습니다. .env 파일을 확인해주세요."
        )
    return value

TELEGRAM_BOT_TOKEN = get_env_var("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = get_env_var("GEMINI_API_KEY")
#FIRECRAWL_API_KEY = get_env_var("FIRECRAWL_API_KEY")
GOOGLE_SEARCH_CX = get_env_var("GOOGLE_SEARCH_CX")
GOOGLE_SEARCH_API_KEY = get_env_var("GOOGLE_SEARCH_API_KEY")
NAVER_API_CLIENT_ID = get_env_var("NAVER_API_CLIENT_ID")
NAVER_API_SECRET_KEY = get_env_var("NAVER_API_SECRET_KEY")

print(TELEGRAM_BOT_TOKEN)