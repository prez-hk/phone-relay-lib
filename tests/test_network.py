from phone_relay.network import TailscaleNetwork


def test_tailscale_ip_detection():
    assert TailscaleNetwork("100.88.12.34").is_tailscale_ip() is True
    assert TailscaleNetwork("192.168.1.23").is_tailscale_ip() is False
    assert TailscaleNetwork("android-phone").is_tailscale_ip() is False
