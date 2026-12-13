import uuid
import traceback

from fastapi import Depends
from sqlalchemy.orm import Session


from app.models import APICheckResult


class DBInterface:

    def create_records(self, api_result_obj_list: list, db) -> dict:
        """
        save all the recs coming from api result obj list
        return: dict with (success | fail) message
        """
        try:

            run_id = uuid.uuid4()  # common id for a batch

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

            return {"message": "Results saved successfully", "is_saved": True}

        except Exception as e:
            print(str(e))
            # traceback.print_exc()
            return {"message": "Failed to save the results", "is_saved": False}
