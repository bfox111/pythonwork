#!/usr/bin/env python


"""

Author: Barbara A. Fox <bfox@ciena.com>

Read in output from the "log view netconf-rpc edit" command.  Reverse the order and print out 
Netconf commands that can be lifted and dropped into a device

Strings are immutable - hence all the crazy variables.

Usage:  convert_log_to_netconf.py <log-output> <netconf-cmds>


"""

import sys
import logging
from lxml import etree
from termcolor import colored
from bs4 import BeautifulSoup as bs
import xml.dom.minidom


class convert_netconf_log():

    def __init__(self):
        self.hdlr = logging.FileHandler('convert.log')
        self.formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')


# Mainline of Program
#


if (len(sys.argv) < 3): 
    print("Convert file with output from log view netconf-rpc edit to another file")   
    print("If no files named, use default input, No output")   
    print("Usage:  convert_log_to_netconf.py <log-output> <netconf-cmds>")

if len(sys.argv) >1:
    netf = sys.argv[1]
else:
    # netf = "logfile-in.txt"
    netf = "shouldwork.txt"

if len(sys.argv) >2:
    outf = sys.argv[2]
else:
    outf = "netconf-out.txt"

net = open(netf, 'r')

if (outf != ''):
    out = open(outf, 'w')
log_file = net.readlines()

# Logged information for each command
cmds = []

# First read in each command as one array of lines in a list
command_dict = {}
get_response = False
error_in_progress = False

for line in log_file:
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
    # elif '+---------------+--------------' in line and get_response == True:
        get_response = False
        command_dict = dict(status = cmd_status, cmd_response= cmd_response)
        cmds.insert(0, command_dict)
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
            print('SHOULD NOT BE HERE')
            print(parsed_line)
            continue
        output = parsed_line[2]

        if request_found or 'RPC Request' in parsed_line[1]:
            request_found = True
            right_string=output[1:]
            size = len(right_string)
            trimmed_string = right_string[:size - 1]
            cmd_response += trimmed_string

for cmd in cmds:

    cmd_status = cmd.get('status')
    xml_response = cmd.get('cmd_response')

    xml_str1 = xml_response.replace('<?xml version="1.0" encoding="UTF-8"?>','')
    xml_str = xml_str1.replace('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>','')

    soup = bs(xml_str)
    prettyHTML = soup.prettify()
    print(prettyHTML)


    dom = xml.dom.minidom.parseString(xml_str)
    pretty_xml_as_string = dom.toprettyxml()
    
    # root = etree.fromstring(xml_str)
    if not ('SUCCESS' in cmd_status):
        print(colored('\n*****************************\n', 'red'))
        print(colored(cmd_status, 'red'))
        print(colored('\n*****************************\n', 'red'))
        print(colored(etree.tostring(root, pretty_print=True).decode(), 'red'))
        if (outf != ''):
            out.writelines('\n*****************************\n')
            out.writelines(cmd_status)
            out.writelines('\n*****************************\n')
            out.writelines(etree.tostring(root, pretty_print=True).decode())
    else:
        print(etree.tostring(root, pretty_print=True).decode())
        if (outf != ''):
            out.writelines(etree.tostring(root, pretty_print=True).decode())

net.close()
if (outf != ''):
    out.close()
