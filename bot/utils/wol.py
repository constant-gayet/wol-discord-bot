from wakeonlan import send_magic_packet

def wake_server(mac_address: str):
    try:
        send_magic_packet(mac_address)
        print(f"[WOL] Magic packet sent to {mac_address}")
        return True
    except Exception as e:
        print(f"[WOL] Failed to send magic packet: {e}")
        return False
