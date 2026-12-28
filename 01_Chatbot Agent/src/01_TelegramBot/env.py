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

print(TELEGRAM_BOT_TOKEN)