import asyncio
import json
import requests
import time


def get_api_urls_config_obj():

    public_api_urls_obj = {}
    with open("public_api_urls.json", mode="r") as json_file:
        public_api_urls_obj = json.load(json_file)

    return public_api_urls_obj


def get_api_obj_list(api_urls_config_obj):
    api_obj_list = api_urls_config_obj.get("apis", [])
    return api_obj_list


def get_api_responses_obj_list(api_obj_list):
    api_responses_obj_list = []

    for api_obj in api_obj_list:
        try:
            api_fetch_start_time = time.perf_counter()
            api_response = requests.get(api_obj["endpoint"], timeout=60)
            api_responses_obj_list.append(
                {
                    "response_type": api_response.headers.get("Content-Type"),
                    "response_body": api_response.text,
                    "response_status": api_response.status_code,
                }
            )
            api_fetch_end_time = time.perf_counter()
            print(
                f"{api_obj['name']} took {(api_fetch_end_time - api_fetch_start_time):.2f} seconds"
            )
        except Exception as e:
            print(f"Exception for {api_obj['name']}, error: {str(e)}")
            continue

    return api_responses_obj_list


def main():

    api_urls_config_obj = get_api_urls_config_obj()
    api_obj_list = get_api_obj_list(api_urls_config_obj=api_urls_config_obj)

    fetch_all_api_start_time = time.perf_counter()
    api_responses_obj_list = get_api_responses_obj_list(api_obj_list=api_obj_list)
    fetch_all_api_end_time = time.perf_counter()

    print(f"api responses list: {api_responses_obj_list}")
    print(
        f"Overall fetch took: {(fetch_all_api_end_time - fetch_all_api_start_time):.2f} seconds"
    )


if __name__ == "__main__":
    main()
