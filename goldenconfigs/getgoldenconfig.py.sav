import sys
import logging
from lxml import etree
from termcolor import colored
from bs4 import BeautifulSoup as bs
import xml.dom.minidom
import re
from ncclient import manager
from ncclient.xml_ import to_ele
from netmiko import ConnectHandler
import time
import json

logger = logging.getLogger('barb')

   
def convert_log_return_calls(cli_cmds, log_file):

    logging.basicConfig(filename='myapp.log', level=logging.INFO)
    logger.info('Started convert_log_return_calls')
    inlog = log_file.splitlines()

    # Logged information for each command
    cmds = []
    num_cli_cmds = len(cli_cmds)
    num_cli_cmds -=1
    

    # First read in each command as one array of lines in a list
    command_dict = {}
    cli_netconf_dict = {}
    out = []
    get_response = False
    error_in_progress = False

    for line in inlog:
        if 'Status' in line:
            parsed_line = line.split('|')
            stat = (parsed_line[2]).strip()
            if 'SUCCESS' in stat:
                cmd_status = 'SUCCESS'
            else:
                error_status = stat
                error_in_progress = True
            cmd_response = ''
            get_response = True
            request_found = False
        elif (('+----------------+----' in line) or ('+---------------+--------------' in line)) and get_response == True:
            get_response = False
            command_dict = dict(status = cmd_status, cmd_response= cmd_response)
            cmds.insert(len(cmds), command_dict)
        elif error_in_progress == True:
            parsed_line = line.split('|')
            output = parsed_line[2]
            if 'Error Type' in line:
                error_type = output.strip()
            elif 'Error Message' in line:
                error_message = output.strip()
            elif 'Error Path' in line:
                error_path = output.strip()
                cmd_status = error_status + ": " + error_type + ' ' + error_message + ': ' + error_path
                error_in_progress = False
        elif get_response == True:
            parsed_line = line.split('|')
            if len(parsed_line) < 3:
              logger.info('SHOULD NOT BE HERE')
              continue
            output = parsed_line[2]

            if request_found or 'RPC Request' in parsed_line[1]:
                request_found = True
                right_string=output[1:]
                size = len(right_string)
                trimmed_string = right_string[:size - 1]
                

                # xml_string = '<rpc xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="4">'
                # modified_xml_string = re.sub(r'message-id="[^"]*"', 'message-id=""', xml_string)
                # print(modified_xml_string)

                rem_msg_id = re.sub(r' message-id="[^"]*"','', trimmed_string)
                # trimmed_string = output.strip()
                cmd_response += rem_msg_id
                # logger.info(cmd_response)
                # logger.info('cmd_response')

    netconf = list()
    for cmd in cmds:

        cmd_status = cmd.get('status')
        xml_response = cmd.get('cmd_response')

        xml_str1 = xml_response.replace('<?xml version="1.0" encoding="UTF-8"?>','')
        xml_str = xml_str1.replace('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>','')

        soup = bs(xml_str, features="lxml")
        prettyHTML = soup.prettify()

        # Because the XML is bad, I'm converting it to HTML first, which cleans it up and
        # then converting that to XML. First I remove the body and html tags. 
        # Then I remove all the white space so the XML pretty doesn't have too many lines.

        nohtmlprettyHTML = prettyHTML.replace('<html>','')
        prettyHTML = nohtmlprettyHTML.replace('</html>','')
        nohtmlprettyHTML = prettyHTML.replace('<body>','')
        prettyHTML = nohtmlprettyHTML.replace('</body>','')
 
        nowhiteHTML= re.sub(r"\s+", " ", prettyHTML)
        prettyHTML= re.sub(r"> <", "><", nowhiteHTML)
        nowhiteHTML= re.sub(r"> ", ">", prettyHTML)
        prettyHTML= re.sub(r" <", "<", nowhiteHTML)

        dom = xml.dom.minidom.parseString(prettyHTML)
        pretty_xml_as_string = dom.toprettyxml()
        # logger.info('pretty_xml_as_string')
        # logger.info(pretty_xml_as_string)

        prettyString = pretty_xml_as_string.replace('<?xml version="1.0" ?>', '')

        if not ('SUCCESS' in cmd_status):
            netconf.append('\n*****************************\n')
            netconf.append(cmd_status)
            netconf.append('\n*****************************\n')
            # netconf.append(etree.tostring(root, pretty_print=True).decode())
            netconf.append(prettyString)
        else:
            netconf.append(prettyString)
            
        cli_netconf_dict = dict(cli = cli_cmds[num_cli_cmds], netconf= prettyString)
        # cli_netconf_dict = dict(cli = cli_cmds[num_cli_cmds], netconf= "".join(str(x) for x in netconf))
        num_cli_cmds -= 1
        # print("".join(str(x) for x in netconf))
        out.insert(0, cli_netconf_dict)
        if num_cli_cmds < 0:
            break

    return (out)


def convert_cli_to_netconf(ip, user, passwd, cli):

    logging.basicConfig(filename='myapp.log', level=logging.INFO)
    logger.info('Started convert_cli_to_netconf')
    logger.info('IP address is %s ', ip)
    logger.info('user is %s ', user)


    config_commands = cli.splitlines()
    while("" in config_commands):
        config_commands.remove("")

    net_connect = ConnectHandler(device_type='ciena_saos', host=ip, username=user, password=passwd)
    logger.info('cli line is set session more off')
    net_connect.send_command_timing( 'set session more off')
    logger.info('cli line is config')
    net_connect.send_command_timing( 'config')
    
    #output = net_connect.send_command_timing( config_commands.strip('\r\n') , strip_prompt=False, strip_command=False, delay_factor=4)
    for c in config_commands:
        logger.info('cli line is %s', c)
        output = net_connect.send_command_timing(c.strip('\r\n'))
        # output = net_connect.send_command_timing(c.strip('\r\n'))

    logger.info('cli line is exit')
    net_connect.send_command_timing( 'exit')
    output = net_connect.send_command_timing('log view netconf-rpc edit')
 
    out_cli_netconf = convert_log_return_calls(config_commands, output)

    net_connect.disconnect()
    
    outstr = ""

    for cli_net in out_cli_netconf:
        print('CLI Command: ',  cli_net['cli'])
        print('NETCONF:     ', cli_net['netconf'])
        newstr = outstr + '\nCLI Command: ' + cli_net['cli'] + '\nNETCONF:     \n' +cli_net['netconf']
        outstr = newstr

    return(newstr)



# from  https://medium.com/@AgnesMbiti/introduction-ede9e9af903a

import subprocess


@csrf_exempt  
def convert_config(request):
    if request.method == 'POST':
        try:
            logger = logging.getLogger('barb')
            logging.basicConfig(filename='myapp.log', level=logging.INFO)
            logger.info('convert_config')

            code = request.POST.get('code', '')
            result = convert_log(code)

            return JsonResponse({'result': result})

        except Exception as e:
            return JsonResponse({'error': str(e)})

    return JsonResponse({'error': 'Invalid request method'})



@csrf_exempt  
def convert_cli(request):

    logger = logging.getLogger('cli_to_netconf')
    logging.basicConfig(filename='myapp.log', level=logging.INFO)
    logger.info('convert_cli')

    if request.method == 'POST':
            try:
                code = request.POST.get('content', '')
                ip_addr = request.POST.get('ip_addr', '')
                username = request.POST.get('username', '')
                passwd = request.POST.get('passwd', '')
                logger.info("Read IP address is %s", ip_addr)
                logger.info("Read username is %s", username)
                logger.info("Read password is %s", passwd)
                logger.info("code is %s:/n", code)

                result = convert_cli_to_netconf(ip_addr, username, passwd, code)
                
                logger.info("After convert_cli_to_netconf")
                return JsonResponse({'result': result})
                    # Do something with the data

            except Exception as e:
                return JsonResponse({'error': str(e)})

    return JsonResponse({'error': 'Invalid request method'})


def convert(request):
    return render(request, "convertlog/logtonetconf.html")

@csrf_exempt 
def convert_cli_new(request):
    logger = logging.getLogger('cli_to_netconf')
    logging.basicConfig(filename='myapp.log', level=logging.INFO)
    logger.info('convert_cli_new')
    if request.method == 'POST':
            try:
                form = ConvertForm(request.POST)
                # logger.info(form)
                logger.info(request.POST["ip_addr"])
                logger.info(request.POST['username'])
                logger.info(request.POST['passwd'])
                logger.info(request.POST['in_cli'])
                # logger.info(request.POST.get('in_cli', ''))

                if form.is_valid():
                    # Process the form data
                    
                    ip_addr = request.POST['ip_addr']
                    username = request.POST['username']
                    passwd = request.POST['passwd']
                    cli = request.POST['in_cli']
                    
                    logger.info("Read IP address is %s", ip_addr)
                    logger.info("Read username is %s", username)
                    logger.info("Read password is %s", passwd)
                    logger.info("CLI is %s", cli)

                    result = convert_cli_to_netconf(ip_addr, username, passwd, cli)
                    logger.info("After convert_cli_to_netconf")
                    logger.info("RESULT")
                    logger.info(result)
                    
                     
                    return JsonResponse({'result': result})
                    # Do something with the data
                else:
                    form = ConvertForm()
                    return JsonResponse({'error': 'Bad input'})
            except Exception as e:
                return JsonResponse({'error': str(e)})



def convert_rpc(request):
    logger = logging.getLogger('cli_to_netconf')
    logging.basicConfig(filename='myapp.log', level=logging.INFO)
    logger.info('convert_rpc')
    
    return render(request, "convertlog/cli_to_netconf.html")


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