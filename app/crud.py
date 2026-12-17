import uuid
import traceback

from fastapi import Depends
from sqlalchemy.orm import Session


from app.models import APICheckResult, CheckRuns


class DBInterface:

    def __init__(self):
        self.api_check_result = APICheckResultRepo()
        self.check_runs = CheckRunsRepo()


class APICheckResultRepo():


    @staticmethod
    def save_records(api_result_obj_list: list, run_id, db) -> None:
            """
            save all the recs coming from api result obj list
            return: None
            """
            try:

                # run_id = uuid.uuid4()  # common id for a batch

                for api_result_obj in api_result_obj_list:
                    api_rec = APICheckResult(
                        name=api_result_obj["name"],
                        endpoint=api_result_obj["endpoint"],
                        response_status=api_result_obj["response_status"],
                        response_type=api_result_obj["response_type"],
                        response_time_ms=api_result_obj["response_time_ms"],
                        is_healthy=api_result_obj["is_healthy"],
                        error=api_result_obj["error"],
                        uuid=run_id,
                    )

                    db.add(api_rec) # Stage the object

                db.commit() # Save all recs to the database


            except Exception as e:
                print(f"[DB API Check Results] error: {e}")
                # traceback.print_exc()

class CheckRunsRepo:


    @staticmethod
    def save_records(run_obj: dict, db) -> None:
        try:
            check_runs_rec = CheckRuns(
                run_uuid=run_obj["run_uuid"],
                total_apis=run_obj["total_apis"],
                healthy_count=run_obj["healthy_count"],
                unhealthy_count=run_obj["unhealthy_count"],
                duration_ms=run_obj["duration_ms"],
            )

            db.add(check_runs_rec)
            db.commit()

        except Exception as e:
            print(f"[DB Check Runs] error: {e}")


