# Convert NETCONF EDIT log information to NETCONF that can be used to configure a 10.x device.

This convert_log_to_netconf program converts the output from the

      log view netconf edit

command to netconf that can be used to configure a 10.x device.

The output from the log is reversed so the commands are printed out in the order they were input to the device.  The log verbiage is removed to output just the NETCONF commands.

The usage is:

   convert_log_to_config <log-output> <netconf-cmds>

The default input file is log-in.txt.
The default output file is netconf-out.txt


If you execute the program on a LINUX system with an input log file called "log" and you want the 
netconf commands to go to a file called "netconf-out", the command to be used is:

   python3 convert_log_to_netconf.py log netconf-out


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
