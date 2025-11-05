#!/usr/bin/env python


"""
Author: Barbara A. Fox <bfox@ciena.com>

Check URLs in SE Bookmarks 



"""


from pandas import DataFrame
import pandas as pd
from simple_salesforce import Salesforce
import xml.etree.ElementTree as ET
import logging
import urllib.request
import getpass
from oktaloginwrapper import OktaLoginWrapper as OLW
import sharepy
from sharepy import connect
from sharepy import SharePointSession
from termcolor import colored
import urllib.request
from urllib.error import HTTPError
import ssl

class check_links():

    def __init__(self):
        self.hdlr = logging.FileHandler('check-links.log')
        self.formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')



# Mainline of Program
#
# Check all the urls to see if they return a good code
#
#  
# 


# csv_file = "/home/baf/tryagain.txt"

# sf = Salesforce(username = 'Enter your SF Username here',
#                 password = 'Enter your SF password here',
#                 instance = 'ciena.lightning.force.com',
#                 security_token = 'Enter your SF Security Token here')


# passwd = getpass.getpass(prompt='Password: ', stream=None)
passwd = 'badpass'
print("password is *", passwd, "*")
try:
    sf = Salesforce(username = 'bfox@ciena.com',
                    password = passwd,
                    instance = 'ciena.lightning.force.com',
                    security_token = 'eA44E9sNHlc1RbgA4E83avx2')
except Exception as e:
    print(colored(e, 'red'))
    print("Salesforce login didn't work - bummer ")

try:
    my_session = OLW.OktaSession('https://ciena.okta.com')
    okta = my_session.okta_auth(username = 'bfox@ciena.com',
                    password = passwd)
except Exception as e:
    print(colored(e, 'red'))
    print("Okta login didn't work - bummer ")

try:

    s = sharepy.connect("https://cienacorp.sharepoint.com",'bfox@ciena.com',passwd)

    if not hasattr(s, 'cookie'):
        print("Sharepoint authentication failed!"); quit()
except Exception as e:
    print(colored(e, 'red'))
    print("Sharepoint login didn't work - bummer ") 

csv_file = "/mnt/c/Users/bfox/Documents/CorpSE-IP-NMS/SE-Bookmarks.csv"
csv = open(csv_file, 'r')
csv_lines = []

g = open('good.txt', 'w')
b = open('bad-403-forbidden.txt', 'w')
c = open('crashed.txt', 'w')


csv_lines = csv.readlines()

for i in csv_lines:
    csv_fields = i.split(',')
    if (len(csv_fields) > 2):
        csv_url = (csv_fields[2]).lstrip()
        try:
            if not csv_url.startswith("http"):
                print("Oops!! ", csv_url)
            else: 
                csv_url_code = urllib.request.urlopen(csv_url).getcode()
                if csv_url_code == 200:
                    print("Good: ", csv_url)
                    g.write(csv_url + '\n')
                else:
                    print("BAD: ")
                    b.write(csv_url + '\n')
        except HTTPError as e:
                ssl._create_default_https_context = ssl._create_unverified_context
                try:
                    csv_url_code = urllib.request.urlopen(csv_url)
                    if csv_url_code == 200:
                        print("Good - FIXED IT: ", colored(csv_url, 'green'))
                        g.write(csv_url + '\n')
                except urllib.error.HTTPError as e:
                    if e.code == 403:
                        b.write(csv_url + '\n')
                        print("Forbidden: ", colored(csv_url, 'blue'))
                    else:
                        print(colored(e, 'red'))
                        c.write(csv_url + '\n')
                        print("CRASHED: ", colored(csv_url, 'red'))
                        pass
        except Exception as enonhttperror:
            print(colored(enonhttperror, 'red'))
            c.write(csv_url + '\n')
            print("CRASHED: ", colored(csv_url, 'red'))
            pass           


csv.close()
g.close()
c.close()
b.close()

