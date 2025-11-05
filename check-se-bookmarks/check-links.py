#!/usr/bin/env python


"""
Author: Barbara A. Fox <bfox@ciena.com>

Check URLs in SE Bookmarks

Okta:       Need to use your phone to accept the 2 factor authentication

"""

import logging
import urllib.request
import getpass
from oktaloginwrapper import OktaLoginWrapper as OLW
from termcolor import colored
import urllib.request
from urllib.error import HTTPError
import math
import sys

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
print(" ")
print(" This program checks url links from a CSV file.  It assumes that all fields are delimited with a comma ','")
print(" When indicating the field with the URL, count the columns starting from 1")
print(" ")
print(" You will need to authenticate with Okta - a push notification will be sent to your phone")
print(" ")
print(" The program outputs three (3) files:")
print("      good.txt          - URLs are accessible.  It is unable to make sure the information on the page is correct.") 
print("      bad_url.txt       - The link is not a URL.  It may be a hyperlink but the program is unable to follow a hyperlink.") 
print("      pw_required.tx    - Further login information is required (cannot log in with Okta login).") 
print(" ")
print(" ")

passwd = 'badpass'

user = input("Email address:  ")
passwd = getpass.getpass(prompt='Okta Password: ', stream=None)

try:
    my_session = OLW.OktaSession('ciena')
    okta = my_session.okta_auth(username = user, password = passwd)
except Exception as e:
    print(colored(e, 'red'))
    print("Okta login didn't work - did you type in the correct password?  Did you authorize with your phone? ")

if len(sys.argv) < 2:
    csv_file = input("Input CSV file name: ")
else:
    csv_file = sys.argv[1]
field_delimiter = ','
if len(sys.argv) < 2:
    url_column_string = input("Which column contains url: ")
    url_column = int(url_column_string)-1
else:
    url_column = sys.argv[2]

csv = open(csv_file, 'r')
csv_lines = []

g = open('good.txt', 'w')
b = open('bad_url.txt', 'w')
c = open('pw_required.txt', 'w')

class AppURLopener(urllib.request.FancyURLopener):
    version = "Mozilla/5.0"
opener = AppURLopener()

csv_lines = csv.readlines()

j = 0

for i in csv_lines:
    j = j+1
    if math.fmod(j, 20) == 0:
        print(".")
    csv_fields = i.split(field_delimiter)
    if (len(csv_fields) > 2):
        csv_url = (csv_fields[2]).lstrip()
        try:
            if not csv_url.startswith("http"):
                print(colored("Oops!! Doesn't start with http: ", 'red'), colored(csv_url, 'blue'))
                b.write(csv_url + '\n')
            else: 
                csv_url_code = urllib.request.urlopen(csv_url).getcode()
                if csv_url_code == 200:
                    g.write(csv_url + '\n')
                else:
                    print("BAD URL: ")
                    b.write(csv_url + '\n')
                    print("Did we get to BAD URL")
        except HTTPError as e:
              
                try:
                    opener = AppURLopener()
                    csv_url_code = opener.open(csv_url)
                    if csv_url_code.code == 200:
                        g.write(csv_url + '\n')
                except urllib.error.HTTPError as e:
                    if e.code == 403:
                        b.write(csv_url + '\n')
                        print(colored("Forbidden: ", 'blue'), colored(csv_url, 'blue'))
                    else:
                        print(colored(e, 'red'))
                        c.write(csv_url + '\n')
                        print(colored("Unable to Access: ", 'red'), colored(csv_url, 'red'))
                        pass
        except Exception as enonhttperror:
            print(colored(enonhttperror, 'red'))
            c.write(csv_url + '\n')
            print(colored("ERROR: ", 'red'), colored(csv_url, 'red'))
            pass           

csv.close()
g.close()
c.close()
b.close()
