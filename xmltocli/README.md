# XML to CLI conversion

This xmltocli program converts config XML backup files to CLI.  The CLI is reversed engineered based on trial and error and has external files to improve it without changing code.  Some of the order and combination information is internal to the device and cannot be coded without that information.

This program takes the XML saved on the device with:

## config backup filename <file>

The file can then be uploaded to a server.  Sample upload command:

## config upload url scp://<server>/<filename> username <user> password <password>

to convert the file use the command:
## python3 convert_xml.py <file.xml> <file.cli> <release (10.4 is default)>


This program opens the xml file and converts it into a tree. It then needs to
manipulate the tree and does this based on information in external files.

    data/keys.json    - for each keyword, what are the keys for any instances in
                        that tree.  The keyword describing the key is dropped and
                        the key is added to the previous keyword.
    data/order.json   - the XML is in alphabetical order.  The 10.x system requires
                        commands in a particular order.  In this file, we describe
                        the order of both the root and the sub-trees.  Anything not
                        specified in the order is left to the end.
    data/combine.json - for CLI commands that require components in the same
                        command, combine should be added to this file.

## In order to build the program on Windows 10:

Open:  https://www.python.org/downloads/windows/
       Download the Windows Executable Installer (I installed Python 3.8.6)

       Make sure python.exe is added to the path

       Run "cmd" to open a window on Windows

       pip -V  
       py -m pip install --user virtualenv
       py -m pip install --upgrade pip
       python3 -m pip --version


       Clone the software:
       git clone https://git.blueplanet.com/bfox/xmltocli.git
       cd xmltocli

      MAKE DIRECTORY WRITEABLE WITH PROPERTIES, DIRECTORY AND ALL SUB-DIRECTORIES

      py -m venv env
      .\env\Scripts\activate

      pip install requests
      env\scripts\python.exe -m pip install --upgrade pip
      pip install --upgrade setuptools


      pip install jsondiff
      pip install jmespath
      pip install requests
      pip install anytree
      pip install xml-python

      To Convert to .exe file:

      pip install pyinstaller
      pyinstaller --onefile convert_xml.py



# RUN the program

##    python convert_xml.py <xml-file> <newcli-file> <release (10.4 is default)>


# Determine what changes have been made in current XML config

    Download a base (factory) config for the release you are running
    Download the new config

    Run convert_xml.py on both files

    Now run xml_diffs.py to see the differences between the 2 configurations:

##    python diff_clis.py <new-cli> <factory-cli> <prepend-str> <release (10.4 is default)>

    4 output files will be created:

    <prepend-str>new_lines.cli       // new lines in new config
    <prepend-str>old_lines.cli       // lines that were in old config but not new config
    <prepend-str>same_lines.cli      // lines in both configs

    <prepend-str>rem_lines.cli       // commands to remove configuration not in new config

    So basically, to see what the configuration has been added since the factory defaults:

                    rem_lines.cli

    followed by
                    new_lines.cli
