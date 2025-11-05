import sys
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    client.connect('10.92.44.34', username='diag', password='ciena123',
                   port=22, timeout=10)
    print("Connection established")
except Exception as e:
    print(f"Connection failed: {e}")
    sys.exit(1)

# Check if the transport is active
transport = client.get_transport()
if not transport or not transport.is_active():
    print("Transport is not active")
    sys.exit(1)

# Open a channel
channel = transport.open_session()
channel.set_combine_stderr(True)
channel.exec_command('show system hostname')
channel.shutdown_write()

print("Command sent, waiting for response")

def response_gen(channel):
    while not channel.exit_status_ready():
        if channel.recv_ready():
            yield channel.recv(4096).decode('utf-8')

    # Handle any remaining data after command completion
    while channel.recv_ready():
        yield channel.recv(4096).decode('utf-8')

# Iterate over each yield as it is given 
for response in response_gen(channel):
    print(response)

# Explicitly close the connection
client.close()
print("Connection closed")