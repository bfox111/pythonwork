#!/usr/bin/env python3


"""
Author: Barbara A. Fox <bfox@ciena.com>

This is a template program.  It is used to generate a golden config.  It opens a csv file.  
The first column is the device you want to ssh to.  The next column is the config file you 
want to save on the device.

You need to access a device of the type for which you want to generate the config.  
It does the following:

   o saves the configuration of the device you are using as "prebarbcfg"
   o opens the cli config file
   o applies each cli command
   o saves the new config file as "barbcfg"
   o secure copies the file to a location in the CAL lab (you can change this, look for scp)
   o reboots the system to the "prebarbcfg" file
   o moves to the next line in the csv file.

After downloading the config, you may need to change the base config that was in the system
you used to generate the golden config.  For example, you may need to change the hostname
   
      system config hostname
      
or the IP address

oc-if:interfaces interface "mgmtbr0"
rib vrf "default" ipv4 
system ntp associations

show running config-diff 

should show you the configuration differences between prebarbcfg and the factory defaults.

To use the file:

python3 getgoldenconfig.py <devices-username> <file.csv> 

For example:

 python3 getgoldenconfig.py diag devices.csv

"""
import sys
import logging
import time
from bs4 import BeautifulSoup as bs
from netmiko import ConnectHandler


logger = logging.getLogger('barb')


def convert_cli_to_netconf(ip, user, passwd, cli, cfgfilename):

    logging.basicConfig(filename='CLItoXML.log', level=logging.INFO)
    logger.info('Started convert_cli_to_netconf')
    logger.info('IP address is %s ', ip)
    logger.info('cfgfilename is  %s', cfgfilename)


    config_commands = cli
    while("" in config_commands):
        config_commands.remove("")

    net_connect = ConnectHandler(device_type='ciena_saos', host=ip, username=user, password=passwd)
    print('connected to ' + ip)
    print(net_connect)
    logger.info('cli line is set session more off')
    net_connect.send_command_timing( 'set session more off')
    logger.info('cli line is config')
    
    
    """
    
    If you want to change the name of the backed up user file, change it from prebarbcfg here.
    
    """
 
    net_connect.send_command_timing( 'config backup filename prebarbcfg overwrite')
    
    
    # Now download the config
    
    net_connect.send_command_timing( 'config')
    
    #output = net_connect.send_command_timing( config_commands.strip('\r\n') , strip_prompt=False, strip_command=False, delay_factor=4)
    for c in config_commands:
        logger.info('cli line is %s', c)
        output = net_connect.send_command_timing(c.strip('\r\n'))
        # output = net_connect.send_command_timing(c.strip('\r\n'))

    logger.info('cli line is exit')
    net_connect.send_command_timing( 'exit')
    
    # Calling the new config file barbcfg.  If you want to change it, change it on the next 2 commands
    
    output = net_connect.send_command_timing('config backup filename barbcfg overwrite')
    logger.info(" after saving config")
    
    #####
    #####  This is where you change where your file is stored.  I'm just appending .xml to the 
    #####  config file name.
    #####
    #####
    
    upload_cmd = 'config upload filename barbcfg url scp://10.92.45.2/home/ubuntu remote-filename ' + cfgfilename + '.xml username ubuntu password ciena123'
    logger.info(" upload command is ")
    logger.info(upload_cmd)
    
    print (" Uploading the config file with the command " + upload_cmd)
    output = net_connect.send_command_timing(upload_cmd)
    
    time.sleep(5)   # give it time to upload
    
    """
    If you changed the backup config file name above, you need to do it here too.  change it from prebarbcfg
    
    """
    net_connect.send_command_timing( 'config reset user-config filename prebarbcfg')
    net_connect.disconnect()
    time.sleep(15)    # give it time to reboot
    




# from  https://medium.com/@AgnesMbiti/introduction-ede9e9af903a

import sys
import getpass


# You want to run this on a clean device - a device with no configuration.  If you access through the console port, it
# can be really clean with no configuration at all.  If you have to ssh into it (as we are doing here), you may need to change the
# ip address at the end.  The IP address cannot be in the new config file or you'll lose connectivity.
#

# The csv file has a separate line for each device.  The column format is:
    
#     ip address, cli file 
    
#     If you leave out the password, put the cli file in the 3rd column and you'll be prompted for the password.
#  For now, I'm saving the current config as barbcfg - so I don't overwrite anyone's config but my own.
#  I'll save the new config with the name of the CLI file with ".xml" 


def main():

    if len(sys.argv) < 3:
        print("Usage: getgoldenconfigs.py <username> <csv file>")
        sys.exit()


    user = sys.argv[1]
    # passwd = getpass.getpass(prompt='Device Password: ', stream=None)
    passwd = 'ciena123'
    csv_file = sys.argv[2]
    print('csv_file is ' + csv_file)

    csv = open(csv_file, 'r')
    csv_lines = []
    cli = []


    # g = open('passed.csv', 'w')
    # b = open('failed.csv', 'w')

    csv_lines = csv.readlines()
    print(csv_lines)
    
    for i in csv_lines:
        csv_fields = i.split(',')

        # in this case, we're assuming the input file contains <device>,<cliFileName>
        if (len(csv_fields) == 2):
            device = (csv_fields[0]).strip()
            config = (csv_fields[1]).strip()
            print("device is " + device)
            print("config file  is " + config)
            cfg = open(config, 'r')
            cli = cfg.readlines()
            print (cli)

            convert_cli_to_netconf(device, user, passwd, cli, config)
            
            cfg.close()
            
            #  You can add a sleep here to let the device complete its config reset
            #  I'm going to start with 2 minutes.
            #  Your mileage may vary.
            
            time.sleep(120)

    csv.close()
 


if __name__ == "__main__":
    main()