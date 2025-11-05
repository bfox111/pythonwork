# check-links

This check-links program checks all the links in the CSV file.  It is unable to determine if the information on the page is correct but it can determine that the page exists.

To check the url links in a file use the command:
## check-links <file> <column-number>

If the filename and column number are not indicated, you will be questioned for them.

You will be asked for your Ciena email and Okta password. 


This program generates three (3) different output files.

    good.txt          - URLs are accessible.  It is unable to make sure the information on the page is correct
    bad_url.txt       - The link is not a URL.  It may be a hyperlink but the program is unable to follow a hyperlink.
    pw_required.tx    - Further login information is required (cannot log in with Okta login).


# RUN the program

##    python check-links.py <file> <column-num> 
or
##    check-links.exe <file> <column-num> 


