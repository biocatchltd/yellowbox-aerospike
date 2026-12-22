import aerospike
from pytest import fixture, mark

from yellowbox_aerospike import AerospikeService


@mark.parametrize("spinner", [True, False])
def test_make_aerospike(docker_client, spinner):
    with AerospikeService.run(docker_client, spinner=spinner):
        pass


@mark.asyncio
async def test_make_aerospike_async(docker_client):
    async with AerospikeService.arun(docker_client):
        pass


@fixture(scope="module")
def aerospike_client(docker_client):
    with AerospikeService.run(docker_client) as service:
        yield service


def test_connection_works(aerospike_client):
    key = (aerospike_client.namespace, "set1", "record-sync")
    bins = {"a": "12"}
    with aerospike_client.client() as client:
        client.put(key, bins)
        (_, meta, resp) = client.select(key, ["a"])
    assert resp == bins
    assert meta["ttl"]
    assert meta["gen"]


@mark.asyncio
async def test_connection_works_async(aerospike_client):
    key = (aerospike_client.namespace, "set1", "record1")
    bins = {"a": "12"}
    with aerospike_client.client() as client:
        client.put(key, bins)
        (_, meta, resp) = client.select(key, ["a"])
    assert resp == bins
    assert meta["ttl"]
    assert meta["gen"]


def test_client_config(aerospike_client):
    key = (aerospike_client.namespace, "set1", "record-config")
    # sending the key is off by default, so the key only comes back in the scan if the config is used
    with aerospike_client.client({"policies": {"write": {"key": aerospike.POLICY_KEY_SEND}}}) as client:
        client.put(key, {"a": 1})
        records = client.scan(aerospike_client.namespace, "set1").results()
    assert "record-config" in [record_key[2] for record_key, _, _ in records]


def test_container_create_kwargs(docker_client):
    with AerospikeService.run(
        docker_client, container_create_kwargs={"environment": {"YELLOWBOX_TEST": "1"}}
    ) as service:
        assert "YELLOWBOX_TEST=1" in service.container.attrs["Config"]["Env"]
        with service.client() as client:
            assert client.is_connected()
