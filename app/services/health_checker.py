import asyncio
import aiohttp
import json
import time

from pathlib import Path

CONCURRENT_REQUEST_LIMIT = 10
REQUEST_TIMEOUT = 15


def get_api_urls_config_obj():

    config_path = Path("api-health-monitor").with_name("public_api_urls.json")

    with config_path.open(mode="r", encoding="utf-8") as json_file:
        return json.load(json_file)


def get_api_obj_list(api_urls_config_obj: dict) -> list:
    api_obj_list = api_urls_config_obj.get("apis", [])

    if not isinstance(api_obj_list, list):
        raise ValueError("apis must be a list")

    for api_obj in api_obj_list:
        if not api_obj["name"] or not api_obj["endpoint"]:
            raise ValueError(f"Invalid API configuration: {api_obj}")

    return api_obj_list


async def fetch_response(session, api_obj, semaphore):
    api_name = api_obj["name"]
    api_url = api_obj["endpoint"]

    async with semaphore:
        start_time = time.perf_counter()

        try:

            async with session.get(api_url) as response:

                response_body = await response.text()

                end_time = time.perf_counter()

                return {
                    "name": api_name,
                    "endpoint": api_url,
                    "response_status": response.status,
                    "response_type": response.headers.get("Content-Type"),
                    # "response_body": response_body,
                    "response_time_ms": round((end_time - start_time) * 1000, 2),
                    "is_healthy": 200 <= response.status < 400,
                    "error": None,
                }

        except TimeoutError:
            error = "Request timed out"

        except aiohttp.ClientError as e:
            error = str(e)

        end_time = time.perf_counter()

        return {
            "name": api_name,
            "endpoint": api_url,
            "response_status": None,
            "response_type": None,
            "response_body": None,
            "response_time_ms": round((end_time - start_time) * 1000, 2),
            "is_healthy": False,
            "error": error,
        }


async def get_api_responses_obj_list(api_obj_list: list) -> list:

    semaphore = asyncio.Semaphore(CONCURRENT_REQUEST_LIMIT)
    timeout = aiohttp.ClientTimeout(REQUEST_TIMEOUT)

    async with aiohttp.ClientSession(timeout=timeout) as session:

        tasks = []

        async with asyncio.TaskGroup() as task_group:

            for api_obj in api_obj_list:

                task = task_group.create_task(
                    fetch_response(
                        session=session,
                        api_obj=api_obj,
                        semaphore=semaphore,
                    )
                )

                tasks.append(task)

    return [task.result() for task in tasks]


# async def main():

#     api_urls_config_obj = get_api_urls_config_obj()

#     api_obj_list = get_api_obj_list(api_urls_config_obj)

#     # fetch_all_api_start_time = time.perf_counter()

#     api_responses_obj_list = await get_api_responses_obj_list(api_obj_list)

    # fetch_all_api_end_time = time.perf_counter()

    # healthy_count = sum(1 for result in api_responses_obj_list if result["is_healthy"])

    # print(f"\nTotal APIs: {len(api_responses_obj_list)}")
    # print(f"Healthy APIs: {healthy_count}")
    # print(f"Unhealthy APIs: {len(api_responses_obj_list) - healthy_count}")

    # print(
    #     f"Overall fetch took: {(fetch_all_api_end_time - fetch_all_api_start_time):.2f} seconds"
    # )

    # print(json.dumps(api_responses_obj_list, indent=4))


# asyncio.run(main())
