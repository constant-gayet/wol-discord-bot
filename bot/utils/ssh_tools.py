import paramiko
import socket
import time
import os

def wait_for_ssh(ip, timeout=60):
    print(f"[SSH] Waiting for {ip} to become reachable...")
    start = time.time()
    while time.time() - start < timeout:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        try:
            sock.connect((ip, 22))
            sock.close()
            print("[SSH] Host reachable.")
            return True
        except socket.error:
            time.sleep(3)
    print("[SSH] Timeout waiting for host.")
    return False

def run_ssh_command(user, ip, key_path, command):
    print(f"[SSH] Running '{command}' on {user}@{ip}")
    try:
        key = paramiko.RSAKey.from_private_key_file(key_path)
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(ip, username=user, pkey=key)
        stdin, stdout, stderr = ssh.exec_command(command)
        output = stdout.read().decode().strip()
        error = stderr.read().decode().strip()
        ssh.close()
        if error:
            print(f"[SSH ERROR] {error}")
        return output
    except Exception as e:
        print(f"[SSH] Command failed: {e}")
        return None
