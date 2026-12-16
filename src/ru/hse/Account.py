from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse

_FIXED_RESPONSES = {
    OperationResponse.CONNECTION_ERROR: OperationResponse.CONNECTION_ERROR_RESPONSE,
    OperationResponse.NOT_LOGGED: OperationResponse.NOT_LOGGED_RESPONSE,
    OperationResponse.INCORRECT_SESSION: OperationResponse.INCORRECT_SESSION_RESPONSE,
}


class Account:
    def __init__(self, login):
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self.active_session = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self):
        return self.active_session

    @staticmethod
    def _convert_response(response, fixed_codes, float_codes):
        if response.code in fixed_codes:
            return _FIXED_RESPONSES[response.code]
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in float_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def withdraw(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.withdraw(self.login, self.active_session, amount)
        return self._convert_response(
            response,
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.INCORRECT_SESSION,
                OperationResponse.NOT_LOGGED,
            ),
            (OperationResponse.NO_MONEY, OperationResponse.SUCCEED),
        )

    def deposit(self, amount):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.deposit(self.login, self.active_session, amount)
        return self._convert_response(
            response,
            (OperationResponse.CONNECTION_ERROR, OperationResponse.NOT_LOGGED),
            (OperationResponse.SUCCEED,),
        )

    def get_balance(self):
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = self.storage.get_balance(self.login, self.active_session)
        return self._convert_response(
            response,
            (
                OperationResponse.CONNECTION_ERROR,
                OperationResponse.NOT_LOGGED,
                OperationResponse.INCORRECT_SESSION,
            ),
            (OperationResponse.SUCCEED,),
        )

    def init_data_storage(self, accounts_data):
        self.storage = accounts_data
