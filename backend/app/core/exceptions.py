from fastapi import HTTPException


class AppHTTPException(HTTPException):
    """HTTPException with optional structured 'code' and 'field' per architecture spec.

    Response body: {"detail": "...", "code": "...", "field": "..."}
    """

    def __init__(
        self,
        status_code: int,
        detail: str,
        code: str | None = None,
        field: str | None = None,
    ) -> None:
        self.code = code
        self.field = field
        super().__init__(status_code=status_code, detail=detail)
