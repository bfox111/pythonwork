#!/usr/bin/env python


"""
Author: Barbara A. Fox <bfox@ciena.com>

Create CLI file from XML  


Determine what changes have been made in current XML config

    Download a base (factory) config for the release you are running
    Download the new config

    Run convert_xml.py on both files

    Now run xml_diffs.py to see the differences between the 2 configurations:

    python diff_clis.py <new-cli> <factory-cli> <prepend-str>

    4 output files will be created:

    <prepend-str>new_lines.cli       // new lines in new config
    <prepend-str>old_lines.cli       // lines that were in old config but not new config
    <prepend-str>same_lines.cli      // lines in both configs

    <prepend-str>rem_lines.cli       // commands to remove configuration not in new config

    So basically, to see what the configuration has been added since the factory defaults:

                    rem_lines.cli

    followed by
                    new_lines.cli


"""


import pprint
import json
import sys
import xml.etree.ElementTree as ET
import logging
import requests
import urllib.request


class check_links():

    def __init__(self):
        self.hdlr = logging.FileHandler('check-links.log')
        self.formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')




# Mainline of Program
#
# Check all the urls to see if they return a good code
#
#  config upload url scp://<ipaddr>/<file> username <user> password <pass>
#
# 



csv_file = "/mnt/c/Users/bfox/Documents/CorpSE-IP-NMS/SE-Bookmarks.csv"
csv = open(csv_file, 'r')
csv_lines = []

g = open('good.txt', 'w')
b = open('bad.txt', 'w')
c = open('crashed.txt', 'w')


csv_lines = csv.readlines()

for i in csv_lines:
    csv_fields = i.split(',')
    csv_url = (csv_fields[2]).lstrip()
    try:
        if not csv_url.startswith("http"):
            print("Oops!! ", csv_url)
        else: 
            csv_url_code = urllib.request.urlopen(csv_url).getcode()
            if csv_url_code == 200:
                print("Good: ")
                g.write(csv_url + '\n')
            else:
                print("BAD: ")
                b.write(csv_url + '\n')
    except Exception:
            c.write(csv_url + '\n')
            print("CRASHED: ")
            pass


csv.close()
g.close()
c.close()
b.close()

# import httplib
# conn = httplib.HTTPConnection("www.python.org")
# conn.request("HEAD", "/")
# r1 = conn.getresponse()
# print r1.status, r1.reason