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
from urllib.request import Request, urlopen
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

passwd = 'badpass'

user = input("Email address:  ")

passwd = getpass.getpass(prompt='SalesForce Password: ', stream=None)
secToken = input('SalesForce Security Token: ')


#
# For SalesForce - go into Settings and Change Password
# A token will be emailed to you
# Use the token and the security code emailed to you to log in.

try:
    sf = Salesforce(username = user,
                    password = 'Sales10Force',
                    instance = 'ciena.lightning.force.com',
                    security_token = 'IElMsEJVedEFu7H17XlIPR1P')
    print(" You successfully connected to SalesForce")
    print (" ")
except Exception as e:
    print(colored(e, 'red'))
    print("Salesforce login didn't work - bummer ")

# # For Okta login, you're going to need to approve on your phone

passwd = getpass.getpass(prompt='Okta Password: ', stream=None)
try:
    my_session = OLW.OktaSession('ciena')
    okta = my_session.okta_auth(username = user,
                    password = passwd)
except Exception as e:
    print(colored(e, 'red'))
    print("Okta login didn't work - bummer ")


# Sharepoint 
try:

    s = sharepy.connect("https://cienacorp.sharepoint.com",username=user,password=passwd)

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

class AppURLopener(urllib.request.FancyURLopener):
    version = "Mozilla/5.0"
opener = AppURLopener()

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
                    g.write(csv_url + '\n')
                else:
                    print("BAD: ")
                    b.write(csv_url + '\n')
        except HTTPError as e:
#                req = Request( url=csv_url, headers={'User-Agent': 'Mozilla/5.0'} )
#                ssl._create_default_https_context = ssl._create_unverified_context
                
                try:
#                    webpage_code = urlopen(req)
                    csv_url_code = opener.open(csv_url)
#                    csv_url_code = urllib.request.urlopen(csv_url)
                    if csv_url_code.code == 200:
                        print("Good - FIXED IT: ", colored(csv_url, 'green'))
                        g.write(csv_url + '\n')
                except urllib.error.HTTPError as e:
                    # req = Request( url=csv_url, headers={'User-Agent': 'Mozilla/5.0'} )
                    # webpage = urlopen(req).read()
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
