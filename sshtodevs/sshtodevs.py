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

def main():

    if len(sys.argv) < 3:
        print("Usage: sshtodevs.py <device-username> <cli file>")
        sys.exit()


    user = sys.argv[1]
    passwd = getpass.getpass(prompt='Device Password: ', stream=None)
    csv_file = sys.argv[2]

    csv = open(csv_file, 'r')
    csv_lines = []

    g = open('passed.csv', 'w')
    b = open('failed.csv', 'w')

    csv_lines = csv.readlines()

    for i in csv_lines:
        csv_fields = i.split(',')

        # in this case, we're assuming the input file contains <system>,<latitude>, <longitude>
        if (len(csv_fields) == 3):
            server = (csv_fields[0]).strip()
            lati = (csv_fields[1]).strip()
            longi = (csv_fields[2]).strip()
            cmd = 'snmp set location \"' + lati + "," + longi + '\"'

            try:

                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                ssh.connect(server, username=user, password=passwd, timeout=10)

                # if you have multiple commands, put them here
                
                ssh_stdin, ssh_stdout, ssh_stderr = ssh.exec_command(cmd)
                ssh.close() 
                g.write(server + ',' + lati + ',' + longi + '\n')
                print ("Server " + server + " complete")
            except Exception as e:
                print(colored(e, 'red'))
                b.write(server + ',' + lati + ',' + longi + '\n')
                print("Failed: ", colored(server, 'red'))

    csv.close()
    g.close()
    b.close()


if __name__ == "__main__":
    main()