from fastapi import HTTPException, status


class CustomExceptions:

    def token_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The token provided is invalid"
        )

    def username_taken_exception(self):
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provided username already taken"
        )

    def role_name_taken_exception(self):
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provided role name already taken"
        )

    def user_credentials_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )

    def user_not_found_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The user was not found"
        )

    def questionnaire_not_found_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The questionnaire was not found"
        )

    def placement_not_found_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The placement was not found"
        )


    def token_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The token provided is invalid"
        )

    def role_not_found_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The role was not found"
        )
    def fav_not_found_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The favorite role was not found"
        )

    def recommended_not_found_exception(self):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The recommended role was not found"
        )

    def bad_request_exception(self, text: str):
        return HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Oops.. {text}"
        )

    def gpt_failed(self):
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Couldn't make a summary"
        )