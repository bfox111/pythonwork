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
import time
from termcolor import colored

def main():

    # if len(sys.argv) < 3:
    #     print("Usage: sshtodevs.py <device-username> <cli file>")
    #     sys.exit()


    # user = sys.argv[1]
    # passwd = getpass.getpass(prompt='Device Password: ', stream=None)
    # csv_file = sys.argv[2]

    user = "diag"
    passwd = "ciena123"
    csv_file = "test10x.csv"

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
            port = (csv_fields[1]).strip()
            state = (csv_fields[2]).strip()
            cmd = 'logical-ports logical-port ' + port + " admin-state " + state
            print(cmd)
            try:

                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                try:
                    ssh.connect(server, username=user, password=passwd, timeout=10)
                except Exception as ex:
                    print(ex)
                time.sleep(3)

                # if you have multiple commands, put them here
                
                # stdin, stdout, stderr = ssh.exec_command("config")
                # for line in stdout.read().splitlines():
                #     print(line)
                # stdin, stdout, stderr = ssh.exec_command(cmd)
                stdin, stdout, stderr = ssh.exec_command("show log state")
                time.sleep(5)
                stdout.channel.recv_exit_status()
                lines = stdout.readlines()
                for line in lines:
                    print(line)
                time.sleep(1)
                # ssh_stdin, ssh_stdout, ssh_stderr = ssh.exec_command("exit")
 
                ssh.close() 
                print ("Server " + server + " complete")
            except Exception as e:
                print(colored(e, 'red'))
                b.write(server + ',' + port + ',' + state + '\n')
                print("Failed: ", colored(server, 'red'))

    csv.close()
    g.close()
    b.close()


if __name__ == "__main__":
    main()