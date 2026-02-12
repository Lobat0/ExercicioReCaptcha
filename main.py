import aiohttp
import asyncio


class CaptchaRepository:
    def __init__(self):
        self.api_key = ""
        self.site_key = ""
        self.website_url = "https://frenqulabi.com/login"

    async def create_task(self):

        payload = {
            "clientKey": self.api_key,
            "task": {
                "type": "RecaptchaV2Task",
                "websiteURL": self.website_url,
                "websiteKey": self.site_key
            }
        }

        async with aiohttp.ClientSession() as session:
            try:
                response = await session.post("https://api.capmonster.cloud/createTask", json=payload)
                data = await response.json(content_type=None)
                print(f"Resposta da requisição create_task: {data}")

                if data.get("errorId") == 0:
                    external_id = data.get("taskId")
                    return external_id
                else:
                    return None
            except Exception as e:
                return None

    async def check_is_ready(self, external_id, max_attempts=30, delay_seconds=5):
        payload = {
            "clientKey": self.api_key,
            "taskId": external_id
        }

        async with aiohttp.ClientSession() as session:
            for attempt in range(max_attempts):
                try:
                    response = await session.post("https://api.capmonster.cloud/getTaskResult", json=payload)
                    data = await response.json(content_type=None)
                    print(f"Resposta da requisição check_is_ready: {data}")

                    if data.get("status") == "ready":
                        token = data.get("solution", {}).get("gRecaptchaResponse")
                        return token

                    if data.get("errorId") != 0:
                        return "ERROR"

                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay_seconds)

                except Exception as e:
                    if attempt < max_attempts - 1:
                        await asyncio.sleep(delay_seconds)
                    else:
                        return None
            return None

async def main():
    repo = CaptchaRepository()
    repo.api_key = ""
    repo.site_key = ""
    repo.website_url = "https://frenqulabi.com/login"

    task_id = await repo.create_task()
    if not task_id:
        print("Não foi possível criar a task.")
        return

    print("Task criada, ID:", task_id)

    token = await repo.check_is_ready(task_id)
    if token:
        print("\n=== TOKEN OBTIDO (gRecaptchaResponse) ===\n")
        print(token)
    else:
        print("Não foi possível obter o token (timeout ou erro).")


if __name__ == "__main__":
    asyncio.run(main())
