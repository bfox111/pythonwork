from netmiko import ConnectHandler
import time
import json


config_commands = ['show ']

net_connect = ConnectHandler(device_type='ciena_saos', host='10.92.44.34', username='diag', password='ciena123')
net_connect.send_command_timing( 'set session more off')
#output = net_connect.send_command_timing( config_commands.strip('\r\n') , strip_prompt=False, strip_command=False, delay_factor=4)
for c in config_commands:
    output = net_connect.send_command_timing(c.strip('\r\n'))

# output1 = json.loads(output)
BGP = json.dumps(output1['ciena-bgp:bgp'] ,indent=4)
BGP_format = output1['ciena-bgp:bgp']
print("AS =" + str(BGP_format['instance'][0]['as']))

for vrf in BGP_format['instance'][0]['vrf']:
    print("VRF_Name =" + str(vrf['name']) , "RD =" + str(vrf['route-distinguisher']) ,"RT =" + str(vrf['route-target']))
    Peers = BGP_format['instance'][0]['peer']
for peer in Peers:
    print ("Peer = " + str(peer['address']) , "Remote_AS=" + str(peer ['remote-as']))

print("closing connection")
net_connect.disconnect()
