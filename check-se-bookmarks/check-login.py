#!/usr/bin/env python


"""
Author: Barbara A. Fox <bfox@ciena.com>

Check URLs in SE Bookmarks 

"""


from pandas import DataFrame
import pandas as pd
from simple_salesforce import Salesforce,SalesforceLogin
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

user = input("Email address:  ")

passwd = getpass.getpass(prompt='SalesForce Password: ', stream=None)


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

#    s = sharepy.connect("cienacorp.sharepoint.com")
    s = sharepy.connect("https://cienacorp.sharepoint.com",username=user,password=passwd)

    if not hasattr(s, 'cookie'):
        print("Sharepoint authentication failed!"); quit()
except Exception as e:
    print(colored(e, 'red'))
    print("Sharepoint login didn't work - bummer ") 


