#!/usr/bin/env python


"""
Author: Barbara A. Fox <bfox@ciena.com>

This is a template program.  It opens a csv file.  The first column is 
the device you want to ssh to.  The next columns can be input to commands
you want to send to the device.   

To use the file:

python3 sshtodevs.py <devices-username> <file.csv> 

"""

import paramiko
import sys
import getpass
from termcolor import colored
from netmiko import ConnectHandler
import time
import json

def main():

    # if len(sys.argv) < 3:
    #     print("Usage: sshtodevs.py <device-username> <cli file>")
    #     sys.exit()


    user = 'diag'
    # passwd = getpass.getpass(prompt='Device Password: ', stream=None)
    passwd = 'ciena123'
    cmd = 'show system hostname\n'
    # cmd = 'config; system config set hostname barb; exit;'

    config_commands = ['log view netconf-rpc edit']

    net_connect = ConnectHandler(device_type='ciena_saos', host='10.92.44.34', username='diag', password='ciena123')
    net_connect.send_command_timing( 'set session more off')
    #output = net_connect.send_command_timing( config_commands.strip('\r\n') , strip_prompt=False, strip_command=False, delay_factor=4)
    for c in config_commands:
        output = net_connect.send_command(c.strip('\r\n'))
        # output = net_connect.send_command_timing(c.strip('\r\n'))
 
    lined_out = output.splitlines()
    # print("\n".join(output.splitlines()[:3]))
    # print("\n".join(output.splitlines()[:3]))
    # print("\n".join(output.splitlines()[:3]))
    for line in lined_out:
        print(line)

    net_connect.disconnect()



if __name__ == "__main__":
    main()