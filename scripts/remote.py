"""SSH fallback for recovering our own session if notebook transport fails."""
import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'vendor'))
import paramiko
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
root=Path(__file__).resolve().parent.parent;key=root/'results/colab_key'
if not key.exists():
 k=Ed25519PrivateKey.generate();key.write_bytes(k.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.OpenSSH,serialization.NoEncryption()));os.chmod(key,0o600);key.with_suffix('.pub').write_bytes(k.public_key().public_bytes(serialization.Encoding.OpenSSH,serialization.PublicFormat.OpenSSH))
proxy=paramiko.ProxyCommand(f'colab ssh --proxy-mode -s pdf-routing -i {key}')
client=paramiko.SSHClient();client.set_missing_host_key_policy(paramiko.AutoAddPolicy());client.connect('colab',username='root',key_filename=str(key),sock=proxy,timeout=30,banner_timeout=30,auth_timeout=30)
stdin,stdout,stderr=client.exec_command(sys.argv[1]);print(stdout.read().decode());print(stderr.read().decode(),file=sys.stderr);client.close()
