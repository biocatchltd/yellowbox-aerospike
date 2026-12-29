# yellowbox-aerospike

Yellowbox service that runs Aerospike in Docker for black-box tests. Derived from [Yellowbox](https://github.com/biocatchltd/yellowbox) (`yellowbox.extras.aerospike`).

## Installation

```bash
pip install yellowbox-aerospike
```

Python 3.14 or later is required. On Python 3.15, version 20.0.0 or later of the Aerospike Python client is required. Docker is required to run the service.

## Usage

```python
from yellowbox.clients import docker_client

from yellowbox_aerospike import AerospikeService


def test_black_box():
    with docker_client() as client, AerospikeService.run(client) as aerospike:
        key = (aerospike.namespace, "set1", "record1")
        bins = {"a": "12"}
        with aerospike.client() as aerospike_client:
            aerospike_client.put(key, bins)
            _, _, resp = aerospike_client.select(key, ["a"])
            assert resp == bins
```

## License

MIT. See [LICENSE](LICENSE).
