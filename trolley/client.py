
import time
import hmac
import hashlib
import json
import requests
import trolley

from trolley.exceptions.invalidFieldException import InvalidFieldException
from trolley.exceptions.unexpectedException import UnexpectedException
from trolley.exceptions.notFoundException import NotFoundException
from trolley.exceptions.authenticationException import AuthenticationException
from trolley.exceptions.authorizationException import AuthorizationException
from trolley.exceptions.invalidFieldException import InvalidFieldException
from trolley.exceptions.tooManyRequestsException import TooManyRequestsException
from trolley.exceptions.downForMaintenanceException import DownForMaintenanceException
from trolley.exceptions.malformedException import MalformedException
from trolley.exceptions.invalidStatusException import InvalidStatusException
from trolley.exceptions.invalidServerConnectionException import InvalidServerConnectionException

# (connect, read) timeout in seconds for every API call. Without a timeout,
# requests waits forever on a stalled connection and blocks the caller.
DEFAULT_TIMEOUT = (10, 120)


class Client(object):
    """
    A class that makes Client requests to the API.
    """

    def __init__(self, config):
        self.config = config

    @staticmethod
    def create(config):
        """
        Factory create method
        """
        return Client(config)

    def sendRequest(self,endpoint,method,body=""):
        try:
            method = method.upper()
            timestamp = int(time.time())
            authorization = self.generate_authorization(timestamp, method, endpoint, self.config, body)

            headers = {'Content-Type': 'application/json',
                       'Authorization': authorization,
                       'X-PR-Timestamp': str(timestamp),
                       'Trolley-Source': 'python-sdk_' + trolley.__version__
                       }
            
            timeout = getattr(self.config, "timeout", DEFAULT_TIMEOUT)

            if method == "GET":
                response = requests.get(self.config.enviroment + endpoint, headers=headers, timeout=timeout)
            elif method == "POST":
                response = requests.post(self.config.enviroment + endpoint, headers=headers, json=body, timeout=timeout)
            elif method == "PATCH":
                response = requests.patch(self.config.enviroment + endpoint, headers=headers, json=body, timeout=timeout)
            elif method == "DELETE":
                response = requests.delete(self.config.enviroment + endpoint, headers=headers, json=body, timeout=timeout)
            else:
                self.throw_status_code_exception(None, "Invalid Method")
            if response.status_code < 200 or response.status_code > 299:
                self.throw_status_code_exception(response.status_code, response.content.decode("utf-8"))

            if not response.content:
                return {}
            data = json.loads(response.content.decode("utf-8"))
            return data

        except requests.exceptions.RequestException as e:
            # Keep the original error (e.g. requests.exceptions.Timeout) as __cause__
            raise InvalidServerConnectionException("Invalid Connection to the server") from e

    def request(self, method, endpoint, body=None):
        """
        Makes an authenticated request to any Trolley API endpoint.
        """
        return self.sendRequest(endpoint, method, "" if body is None else body)

    def get(self, endpoint):
        """
        Makes an HTTP GET request to the API
        """
        return self.sendRequest(endpoint,"GET")

    def post(self, endpoint, body):
        """
        Makes an HTTP POST request to the API
        """
        return self.sendRequest(endpoint,"POST",body)

    def patch(self, endpoint, body):
        """
        Makes an HTTP PATCH request to the API
        """
        return self.sendRequest(endpoint,"PATCH",body)   

    def delete(self, endpoint, body={}):
        """
        Makes an HTTP DELETE request to the API
        """
        return self.sendRequest(endpoint,"DELETE", body)

    def generate_authorization(self,timestamp, method, endpoint, config, body=''):
        """
        Generates an authorization signature for the request header
        """
        if body != '':
            body = json.dumps(body)
        message = str(timestamp) + '\n' + method + \
            '\n' + endpoint + '\n' + body + '\n'
        key = bytes(self.config.private_key.encode('utf-8'))
        signature = hmac.new(key, msg=message.encode(
            'utf-8'), digestmod=hashlib.sha256).hexdigest()
        return 'prsign ' + self.config.public_key + ':' + signature
    @staticmethod
    def throw_status_code_exception(status_code, message):
        """
        Throws an exception based on the type of error
        """
        if status_code == 400:
            raise MalformedException(message)
        elif status_code == 401:
            raise AuthenticationException(message)
        elif status_code == 403:
            raise AuthorizationException(message)
        elif status_code == 404:
            raise NotFoundException(message)
        elif status_code == 406:
            raise InvalidStatusException(message)
        elif status_code == 429:
            raise TooManyRequestsException(message)
        elif status_code == 500:
            raise InvalidServerConnectionException(message)
        elif status_code == 503:
            raise DownForMaintenanceException(message)
        else:
            raise UnexpectedException(
                'Unexpected HTTP_RESPONSE # ' + str(status_code) + " " + message)
