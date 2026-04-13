from pydantic import BaseModel, Field


class VerificationResponseModel(BaseModel):
    """
    Model for the response of the verification endpoint.
    """
    recheck: bool = Field(..., description="True if verification should be rechecked. False if judgment is final.")
    message: str = Field(..., description="Short answer why to recheck")