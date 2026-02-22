import requests

class APIClient:

    def __init__(self):
        self.last_response = None

    def call(self, method, url, headers=None, payload=None):
        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            json=payload
        )
        self.last_response = response
        return response