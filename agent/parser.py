from typing import Optional

from pydantic import BaseModel


class AgentPlan(BaseModel):

    intent: str

    group_by: Optional[str] = None

    target: Optional[str] = None

    operation: Optional[str] = None

    filters: Optional[dict] = None

    visualization: Optional[str] = None

    top_n: Optional[int] = None

    bottom_n: Optional[int] = None

    date_filter: Optional[str] = None  # "this_month", "last_month", "last_30_days", "last_90_days"
    
    date_column: Optional[str] = "survey_date"

    distance: Optional[int] = None

    # For aggregation
    columns_to_correlate: Optional[list] = None
    
    # For mapping
    latitude_col: Optional[str] = "latitude"
    
    longitude_col: Optional[str] = "longitude"
    
    map_color_col: Optional[str] = None