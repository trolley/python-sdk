[![Latest Stable Version](https://img.shields.io/pypi/v/trolleyhq.svg)](https://pypi.python.org/pypi/trolleyhq)

# Trolley Python SDK

A native [Python](https://www.python.org/) SDK for the Trolley API



## Installation

Use pip to install the latest version of the package

```
$ pip install trolleyhq
```



#### Dependencies

* Python
* [requests](http://docs.python-requests.org/en/latest/)
* [Mock](https://pypi.org/project/mock/) - For unit tests



## Getting Started

```python
from trolley.configuration import Configuration

client = Configuration.gateway("ACCESS_KEY","SECRET_KEY")
response = client.recipient.find("R-WJniNq7PUAJetimmJ4")

print(response.id)
```

### Timeouts

Every API call has a timeout of 10 seconds to connect and 120 seconds to read the response. Change it with `timeout` (seconds, or a `(connect, read)` tuple, as in [requests](https://requests.readthedocs.io/en/latest/user/advanced/#timeouts)):

```python
client = Configuration.gateway("ACCESS_KEY", "SECRET_KEY", timeout=(5, 60))
```

A timeout raises `InvalidServerConnectionException`. If it happens on a call that creates or changes something (for example, processing a batch), the request may still have reached Trolley: check the resource before retrying it.



## Running Tests

```
// unit tests
$ python -m unittest test/unit/testBalances.py

//integration tests
$ python test/integration/RecipientTest.py
```



## Documentation

Documentation about how to use our Python SDK is available at https://docs.trolley.com/

Besides that, methods should all have Python Doc comments to help you understand their usage.
